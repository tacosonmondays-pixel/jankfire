--!strict
-- THE HOUSE's piano, the player's side (29 Nov, the owner: "can you make the piano better modeled with keys that work,
-- and it can be playable?"; main: keyboard keys map to piano keys, an on-screen key strip with no other text, pressed
-- keys go down, positional for others, recorded notes). Sitting on a piano's bench (a HubSeat with the attribute Piano)
-- brings up the strip of its 25 keys above the dock; the keyboard plays it in two rows (Z..M and its sharps on S D G H J
-- = C4..B4; Q..U and its sharps on 2 3 5 6 7 = C5..B5; I = C6), a click or a tap on a key plays it too. Each note is
-- the key's own recording (HuntConfig.PIANO.notes) played at the key in the world, so everyone near hears it there.
-- While you play, the keys don't reach the game's other moves (an invisible text box holds them; Space stands you up).
-- Standing up takes it all away
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local PIANO = HC.PIANO or {}
local NOTES: { [string]: number } = PIANO.notes or {}
local remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("HuntPiano", 30) :: RemoteEvent?
local Keys: any = nil
do
	local m = script.Parent:FindFirstChild("Keys")
	if m and m:IsA("ModuleScript") then local ok, r = pcall(require, m); if ok then Keys = r end end
end
local function touch(): boolean return Keys ~= nil and Keys.isTouch() end
-- (3 Dec, the owner: "I got stuck on it because I didn't know how to get off"; jumping stays the way off) a LEAVE
-- button with the jump's key on it, over the strip (HuntLeave)
local Leave: any = nil
pcall(function() Leave = require(script.Parent:WaitForChild("HuntLeave", 5)) end)

-- the keyboard's two rows: the key's note
local K = Enum.KeyCode
local MAP: { [EnumItem]: string } = {
	[K.Z] = "C4", [K.S] = "C#4", [K.X] = "D4", [K.D] = "D#4", [K.C] = "E4", [K.V] = "F4", [K.G] = "F#4", [K.B] = "G4",
	[K.H] = "G#4", [K.N] = "A4", [K.J] = "A#4", [K.M] = "B4",
	[K.Q] = "C5", [K.Two] = "C#5", [K.W] = "D5", [K.Three] = "D#5", [K.E] = "E5", [K.R] = "F5", [K.Five] = "F#5",
	[K.T] = "G5", [K.Six] = "G#5", [K.Y] = "A5", [K.Seven] = "A#5", [K.U] = "B5", [K.I] = "C6",
}
local CAP: { [string]: string } = {}
for code, note in MAP do
	local n = code.Name
	CAP[note] = if n == "Two" then "2" elseif n == "Three" then "3" elseif n == "Five" then "5" elseif n == "Six" then "6" elseif n == "Seven" then "7" else n
end

-- ------------------------------------------------------------------ the sound and the key going down
local base: { [BasePart]: CFrame } = {}
local function dip(key: BasePart)
	local b = base[key]
	if not b then b = key.CFrame; base[key] = b end
	key.CFrame = b * CFrame.Angles(math.rad(4), 0, 0)
	TweenService:Create(key, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.08), { CFrame = b }):Play()
end
-- (3 Dec, the owner: "the piano isn't responsive and feels laggy") each key's recording made once and loaded ahead
-- (ContentProvider, as soon as the house is here), so a press plays at once; a key still sounding plays a copy over it
local ready: { [BasePart]: Sound } = {}
local function soundFor(key: BasePart): Sound?
	local s = ready[key]
	if s and s.Parent then return s end
	local id = NOTES[tostring(key:GetAttribute("Note"))]
	if not id then return nil end
	local n = Instance.new("Sound")
	n.Name = "Note"; n.SoundId = "rbxassetid://" .. id
	n.Volume = PIANO.volume or 0.6
	n.RollOffMode = Enum.RollOffMode.InverseTapered; n.RollOffMinDistance = 10; n.RollOffMaxDistance = PIANO.near or 70
	n.Parent = key
	ready[key] = n
	return n
end
local function preload(piano: Instance)
	local list = {}
	for i = 1, 25 do
		local k = piano:FindFirstChild("Key" .. i)
		if k and k:IsA("BasePart") then
			local s = soundFor(k)
			if s then table.insert(list, s) end
		end
	end
	if #list > 0 then task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync(list) end) end) end
end
local function sound(key: BasePart)
	local s = soundFor(key)
	if not s then return end
	if s.IsPlaying then
		local c = s:Clone(); c.Parent = key; c:Play()
		task.delay(7, function() c:Destroy() end)
	else
		s.TimePosition = 0
		s:Play()
	end
end
task.spawn(function()
	local map = workspace:WaitForChild("Map")
	local house = map:WaitForChild(HC.HOUSE or "HuntHouse", 120)
	if not house then return end
	for _, d in house:GetDescendants() do if d:IsA("Model") and d.Name == "Piano" then preload(d) end end
end)
local function play(piano: Instance, index: number)
	local key = piano:FindFirstChild("Key" .. index)
	if not (key and key:IsA("BasePart")) then return end
	sound(key)
	dip(key)
end
if remote then
	remote.OnClientEvent:Connect(function(piano: Instance, index: number)
		if typeof(piano) == "Instance" and type(index) == "number" then play(piano, index) end
	end)
end

-- ------------------------------------------------------------------ the strip (while you sit at a piano)
local gui: ScreenGui? = nil
local holder: TextBox? = nil
local at: Instance? = nil -- the piano you sit at
local byNote: { [string]: { index: number, ui: GuiObject, black: boolean } } = {}
local WHITE_UP, WHITE_DOWN = Color3.fromRGB(238, 236, 230), Color3.fromRGB(196, 194, 188)
local BLACK_UP, BLACK_DOWN = Color3.fromRGB(30, 30, 33), Color3.fromRGB(78, 78, 84)

local function press(note: string, down: boolean)
	local k = byNote[note]
	if not k then return end
	local ui = k.ui :: any
	ui.BackgroundColor3 = if k.black then (if down then BLACK_DOWN else BLACK_UP) else (if down then WHITE_DOWN else WHITE_UP)
	if not down or not at then return end
	play(at, k.index)
	if remote then remote:FireServer(k.index) end
end

local function standUp()
	if holder then holder:ReleaseFocus() end
	local hum = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		-- (4 Dec, the verify Play: Jump alone did nothing, Move.client writes the Humanoid's jump itself every frame, so the
		-- LEAVE button left you seated; off the seat outright, as the server's SeatOff does)
		hum.Sit = false
		hum:ChangeState(Enum.HumanoidStateType.Jumping)
		hum.Jump = true
	end
end
local function close()
	at = nil
	if Leave then pcall(Leave.hide, "piano") end
	if holder and holder:IsFocused() then holder:ReleaseFocus() end
	if gui then gui:Destroy() end
	gui = nil; holder = nil
	byNote = {}
end

local function open(piano: Instance)
	close()
	at = piano
	preload(piano)
	local sg = Instance.new("ScreenGui")
	sg.Name = "HuntPianoKeys"; sg.ResetOnSpawn = false; sg.IgnoreGuiInset = true; sg.DisplayOrder = 7
	local small = touch()
	local WW, WH = if small then 30 else 40, if small then 104 else 132
	local BW, BH = math.floor(WW * 0.62), math.floor(WH * 0.6)
	local keys = {}
	for i = 1, 25 do
		local kp = piano:FindFirstChild("Key" .. i)
		if kp then table.insert(keys, { i = i, note = tostring(kp:GetAttribute("Note")), black = kp:GetAttribute("Black") == true }) end
	end
	local whites = 0
	for _, k in keys do if not k.black then whites += 1 end end
	local strip = Instance.new("Frame")
	strip.Name = "Strip"; strip.AnchorPoint = Vector2.new(0.5, 1); strip.Position = UDim2.new(0.5, 0, 1, -128)
	strip.Size = UDim2.fromOffset(whites * WW, WH); strip.BackgroundTransparency = 1
	strip.Parent = sg
	local w = 0
	for _, k in keys do
		local b = Instance.new("TextButton")
		b.AutoButtonColor = false; b.BorderSizePixel = 0
		b.Text = if small then "" else (CAP[k.note] or "")
		b.Font = Enum.Font.GothamBold; b.TextSize = 13
		b.TextYAlignment = Enum.TextYAlignment.Bottom
		if k.black then
			b.BackgroundColor3 = BLACK_UP; b.TextColor3 = Color3.fromRGB(150, 150, 156)
			b.Size = UDim2.fromOffset(BW, BH); b.Position = UDim2.fromOffset(w * WW - BW / 2, 0); b.ZIndex = 3
		else
			b.BackgroundColor3 = WHITE_UP; b.TextColor3 = Color3.fromRGB(120, 118, 112)
			b.Size = UDim2.fromOffset(WW - 2, WH); b.Position = UDim2.fromOffset(w * WW + 1, 0); b.ZIndex = 2
			w += 1
		end
		local pad = Instance.new("UIPadding"); pad.PaddingBottom = UDim.new(0, 6); pad.Parent = b
		local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0, 4); c.Parent = b
		b.Parent = strip
		byNote[k.note] = { index = k.i, ui = b, black = k.black }
		local note = k.note
		b.MouseButton1Down:Connect(function() press(note, true) end)
		b.MouseButton1Up:Connect(function() press(note, false) end)
		b.MouseLeave:Connect(function() local e = byNote[note]; if e then (e.ui :: any).BackgroundColor3 = if e.black then BLACK_UP else WHITE_UP end end)
	end
	-- (a keyboard: the keys go to an invisible text box, so the game's own moves don't hear them)
	if not small then
		local tb = Instance.new("TextBox")
		tb.Name = "Hold"; tb.Size = UDim2.fromOffset(1, 1); tb.Position = UDim2.fromOffset(-10, -10); tb.BackgroundTransparency = 1
		tb.TextTransparency = 1; tb.Text = ""; tb.ClearTextOnFocus = true; tb.TextEditable = true
		tb.Parent = sg
		tb:GetPropertyChangedSignal("Text"):Connect(function() if tb.Text ~= "" then tb.Text = "" end end)
		tb.FocusLost:Connect(function()
			task.delay(0.15, function()
				if at == piano and gui == sg and UIS:GetFocusedTextBox() == nil then tb:CaptureFocus() end
			end)
		end)
		holder = tb
	end
	sg.Parent = pg
	gui = sg
	if holder then holder:CaptureFocus() end
	if Leave then pcall(Leave.show, "piano", standUp, UDim2.new(0.5, 0, 1, -128 - WH - 12)) end
end

UIS.InputBegan:Connect(function(io: InputObject)
	if not at then return end
	local f = UIS:GetFocusedTextBox()
	if f ~= nil and f ~= holder then return end -- (typing in the chat)
	if io.KeyCode == Enum.KeyCode.Space then
		standUp() -- (stand up: the jump the text box held)
		return
	end
	local note = MAP[io.KeyCode]
	if note then press(note, true) end
end)
UIS.InputEnded:Connect(function(io: InputObject)
	if not at then return end
	local note = MAP[io.KeyCode]
	if note then press(note, false) end
end)

-- sitting down at a piano / getting up
local function watch(ch: Model)
	local hum = ch:WaitForChild("Humanoid", 10) :: Humanoid?
	if not hum then return end
	local function check()
		local seat = hum.SeatPart
		local bench = seat and seat.Parent
		if bench and bench:IsA("BasePart") and bench:GetAttribute("Piano") == true and bench.Parent then
			if at ~= bench.Parent then open(bench.Parent) end
		elseif at then
			close()
		end
	end
	hum:GetPropertyChangedSignal("SeatPart"):Connect(check)
	hum.Died:Connect(close)
	check()
end
if me.Character then task.spawn(watch, me.Character) end
me.CharacterAdded:Connect(function(ch) close(); watch(ch) end)
