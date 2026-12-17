--!strict
-- HIT POP (4 Dec 2026, the owner: "When you hit someone should they turn red? Could the number above their head be more
-- stylized like persona 5 font normal is white crit is red?"). What the shooter sees when a hit lands (Arsenal's Dmg
-- handler, only on your own hits):
--   HitPop.flash(model, crit)   the body flashes red: held about 0.08 s, eased out in 0.18 s, stronger on a crit. ONE Highlight per
--                               target, made once and switched off between flashes (Roblox draws at most 31 at once),
--                               DepthMode Occluded so it never shows through a wall. Off: GRAPHICS > HIT FLASH
--   HitPop.number(at, amount, crit, model)   the damage number over their head, in our own comic treatment (LuckiestGuy,
--                               each digit tipped and sized a touch differently, a thick black edge, a hard shadow
--                               offset down-right): white, a crit red on a jagged black burst with a white rim
--                               (tools/roblox/crit_burst.py). It pops (x1.4 to x1 in 0.08 s, a crit x1.25), drifts up and a little
--                               sideways and fades. Hits on one target close together add up into one running total.
--                               It hangs over the head and is lifted clear of the point it's pinned to, so it never sits
--                               on the crosshair. Off: HUD > DAMAGE NUMBERS (FightHud asks first)
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local HP = {}
HP.BURST = "rbxassetid://111187639833140" -- (the crit burst: a black star with uneven spikes and a white jagged rim)
HP.FONT = Font.fromEnum(Enum.Font.LuckiestGuy) -- (Bangers first: its tipped 7 read as a 1 in the Play test, 4 Dec)
HP.WHITE = Color3.fromRGB(255, 255, 255)
HP.RED = Color3.fromRGB(255, 58, 58)
HP.FLASH = Color3.fromRGB(255, 36, 36)
HP.STACK = 0.45 -- (seconds: another hit on the same target this soon adds to its number)
HP.LIFE = 0.9 -- (seconds a number stays after its last hit)
HP.MAX_FLASH = 20 -- (never more lit at once: the place's other Highlights need room under Roblox's 31)

local function setting(k: string): any
	local ok, S = pcall(function() return require(script.Parent:WaitForChild("Settings", 2) :: ModuleScript) :: any end)
	if ok and type(S) == "table" and S.get then return S.get(k) end
	return nil
end

-- ---------------------------------------------------------------- the flash
local lit: { [Instance]: { h: Highlight, tok: number } } = setmetatable({}, { __mode = "k" }) :: any
local litN = 0
function HP.flash(model: Instance?, crit: boolean?)
	if typeof(model) ~= "Instance" or not (model :: Instance):IsA("Model") or not (model :: Instance):IsDescendantOf(workspace) then return end
	if setting("gfx.hitFlash") == false then return end
	local m = model :: Model
	local e = lit[m]
	if not e then
		if litN >= HP.MAX_FLASH then return end
		local h = Instance.new("Highlight")
		h.Name = "HitFlash"; h.Adornee = m; h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.FillColor = HP.FLASH; h.OutlineColor = HP.FLASH; h.FillTransparency = 1; h.OutlineTransparency = 1; h.Enabled = false
		h.Parent = m
		e = { h = h, tok = 0 }
		lit[m] = e
	end
	local en = e :: { h: Highlight, tok: number }
	en.tok += 1
	local my = en.tok
	local h = en.h
	if not h.Enabled then litN += 1; h.Enabled = true end
	-- (critic round 1: a flat solid red read as a material swap. now a lighter fill so the body's shading shows
	-- through, a firm red rim, and a hot white-to-red start, like a hit's flash)
	-- (main, 4 Dec, for the owner: "make it read a little stronger": about 0.45 for 0.08 s, then ease out; a crit more)
	local fill = if crit then 0.35 else 0.45
	h.FillColor = Color3.fromRGB(255, 236, 230)
	TweenService:Create(h, TweenInfo.new(0.04, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FillTransparency = fill, OutlineTransparency = 0, FillColor = HP.FLASH }):Play()
	task.delay(0.08, function()
		if en.tok ~= my then return end
		TweenService:Create(h, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
		task.delay(0.19, function()
			if en.tok ~= my or not h.Enabled then return end
			h.Enabled = false; litN = math.max(0, litN - 1)
		end)
	end)
end

-- the body died and the death's own pop takes over (KillFx, 17 Dec 2026): its flash ends now
function HP.clear(model: Instance?)
	local en = if model then lit[model] else nil
	if not en then return end
	en.tok += 1
	if en.h.Enabled then en.h.Enabled = false; litN = math.max(0, litN - 1) end
end

-- ---------------------------------------------------------------- the numbers
type Pop = { att: Attachment, bb: BillboardGui, box: Frame, scale: UIScale, total: number, crit: boolean, last: number, tok: number, side: Vector3 }
local pops: { [Instance]: Pop } = setmetatable({}, { __mode = "k" }) :: any
local rng = Random.new()

local function sizeK(): number
	local cam = workspace.CurrentCamera
	local y = if cam then cam.ViewportSize.Y else 900
	return math.clamp(y / 900, 0.62, 1.3) -- (a phone's 390 tall gets about 0.62, 1080p 1.2)
end

-- the number's pieces, drawn again whenever it changes (a running total)
-- the digit pictures (4 Dec 2026, the owner's pick of the styles sheet, "B comic!! Easily"): each digit its own image,
-- B's heavy round digit with its thick black edge and hard shadow baked in (tools/roblox/dmg_digits.py game), white for a
-- body hit, red for a crit; every image 152 tall, the digit's font size 112 in it. a digit with no picture yet is drawn
-- with the font, the same look
HP.DIGITS = {
	white = { ["0"] = 88625072963321, ["1"] = 106485850398056, ["2"] = 109040975313028, ["3"] = 137220068500319,
		["4"] = 114916846723416, ["5"] = 74886531967381, ["6"] = 116130159836838, ["7"] = 95365426090020,
		["8"] = 122015743367530, ["9"] = 78163438708828 },
	red = { ["0"] = 130500441179613, ["1"] = 83057796196864, ["2"] = 121974588378703, ["3"] = 92620580710265,
		["4"] = 119397724624780, ["5"] = 97743164454377, ["6"] = 122809003381062, ["7"] = 71181376725440,
		["8"] = 92029700418359, ["9"] = 127778478306891 },
} :: { [string]: { [string]: number } } -- (all 20 uploaded and approved, 4 Dec 2026 10:34 UTC: the owner's "I okay the damage fonts thingies")
HP.ASPECT = { ["0"] = 0.743, ["1"] = 0.572, ["2"] = 0.651, ["3"] = 0.664, ["4"] = 0.671, ["5"] = 0.664, ["6"] = 0.697,
	["7"] = 0.651, ["8"] = 0.697, ["9"] = 0.684 } :: { [string]: number }
HP.IMG_K = 152 / 112 -- (a digit picture's height for its font size)
-- (4 Dec 2026, publish prep: while only 9 of the 20 digit pictures were up, every digit drew with the font, since a
-- number mixing pictures and font digits looked uneven. all 20 are approved now: pictures on. false = the font again)
HP.IMAGES_ON = true
HP.MIN_PX = 30 -- (a 1-2 digit hit never draws its digits smaller than this many pixels, a crit 34: a phone's floor)

local function draw(p: Pop)
	for _, c in p.box:GetChildren() do if not c:IsA("UIScale") then c:Destroy() end end
	local k = sizeK()
	local text = tostring(math.floor(p.total + 0.5))
	local base = (if p.crit then 42 else 38) * k -- (critic round 1: a size up, it read cramped at range; a crit 46 -> 42, 11 Dec)
	if #text <= 2 then base = math.max(base, HP.MIN_PX + (if p.crit then 4 else 0)) end
	base = math.floor(base + 0.5)
	local seed = p.total * 7.31 + #text
	local r = Random.new(math.floor(seed * 1000) % 2147483647)
	-- each digit's size, tip and width first, so the row can be centred
	local set = if HP.IMAGES_ON then HP.DIGITS[if p.crit then "red" else "white"] else {}
	local digits = {}
	local total = 0
	for i = 1, #text do
		local ch = string.sub(text, i, i)
		-- (critic round 1: the tip and size jitter barely showed: about 10 degrees either way, sizes 15-20% apart)
		local s = math.floor(base * r:NextNumber(0.86, 1.18) + 0.5)
		local rot = (if i % 2 == 0 then 1 else -1) * r:NextNumber(5, 12)
		local img = set[ch]
		local w = if img then s * HP.IMG_K * (HP.ASPECT[ch] or 0.68) else s * 0.62
		local step = w * (if img then 0.8 else 1) -- (the baked edge and shadow overlap the next digit a little)
		table.insert(digits, { ch = ch, s = s, rot = rot, img = img, w = w, step = step })
		total += step
	end
	local h = math.floor(base * 1.5)
	local wAll = total + base * 0.5
	p.bb.Size = UDim2.fromOffset(math.floor(wAll * (if p.crit then 1.7 else 1.2)), math.floor(h * (if p.crit then 1.6 else 1.2)))
	-- (the crit burst: 2.1 x 1.9 of the digit row until 11 Dec 2026, the owner: "the big effect for when you land a headshot can be a
	-- bit smaller so its not as big and jarring during gameplay". 1.7 x 1.6 frames the number instead of filling the view round it;
	-- 1.5 x 1.4 let the digits run onto the white rim)
	if p.crit then
		local b = Instance.new("ImageLabel")
		b.Name = "Burst"; b.BackgroundTransparency = 1; b.Image = HP.BURST; b.ScaleType = Enum.ScaleType.Stretch
		b.AnchorPoint = Vector2.new(0.5, 0.5); b.Position = UDim2.fromScale(0.5, 0.5); b.Size = UDim2.fromScale(1, 1); b.ZIndex = 1
		b.Rotation = r:NextNumber(-16, 16) -- (tipped, not a level sticker: critic)
		b.Parent = p.box
	end
	local x = -total / 2
	for i, d in digits do
		local cx = x + d.step / 2
		x += d.step
		local dy = (if i % 2 == 0 then 1 else -1) * d.s * 0.03
		if d.img then
			local im = Instance.new("ImageLabel")
			im.Name = "Digit"; im.BackgroundTransparency = 1; im.Image = "rbxassetid://" .. tostring(d.img); im.ScaleType = Enum.ScaleType.Fit
			im.AnchorPoint = Vector2.new(0.5, 0.5); im.Position = UDim2.new(0.5, cx, 0.5, dy)
			im.Size = UDim2.fromOffset(math.floor(d.w + 0.5), math.floor(d.s * HP.IMG_K + 0.5)); im.Rotation = d.rot; im.ZIndex = 3
			im.Parent = p.box
		else
			local ch, s = d.ch, d.s
			local function digit(name: string, color: Color3, dx: number, ddy: number, z: number)
				local t = Instance.new("TextLabel")
				t.Name = name; t.BackgroundTransparency = 1; t.FontFace = HP.FONT; t.Text = ch; t.TextSize = s; t.TextColor3 = color
				t.AnchorPoint = Vector2.new(0.5, 0.5); t.Position = UDim2.new(0.5, cx + dx, 0.5, dy + ddy); t.Size = UDim2.fromOffset(math.floor(d.w) + 8, s + 8)
				t.Rotation = d.rot; t.ZIndex = z
				local st = Instance.new("UIStroke")
				st.Color = Color3.new(0, 0, 0); st.Thickness = math.max(2, math.floor(s * 0.09 + 0.5)); st.LineJoinMode = Enum.LineJoinMode.Round
				st.Parent = t
				t.Parent = p.box
			end
			local off = math.max(2, math.floor(s * 0.08 + 0.5))
			digit("Shadow", Color3.new(0, 0, 0), off, off, 2) -- (the hard shadow, down and right)
			digit("Digit", if p.crit then HP.RED else HP.WHITE, 0, 0, 3)
		end
	end
end

local function fade(p: Pop, my: number)
	task.delay(HP.LIFE - 0.3, function()
		if p.tok ~= my then return end
		for _, c in p.box:GetDescendants() do
			if c:IsA("TextLabel") then TweenService:Create(c, TweenInfo.new(0.3), { TextTransparency = 1 }):Play()
			elseif c:IsA("UIStroke") then TweenService:Create(c, TweenInfo.new(0.3), { Transparency = 1 }):Play()
			elseif c:IsA("ImageLabel") then TweenService:Create(c, TweenInfo.new(0.3), { ImageTransparency = 1 }):Play() end
		end
		task.delay(0.32, function()
			if p.tok ~= my then return end
			p.att:Destroy()
		end)
	end)
end

-- where a number hangs: over the target's head (its Head, else its root), else over the hit
local function anchor(model: Instance?, at: Vector3): Vector3
	if typeof(model) == "Instance" and (model :: Instance):IsA("Model") then
		local m = model :: Model
		local head = m:FindFirstChild("Head") :: BasePart?
		if head and head:IsA("BasePart") then return head.Position + Vector3.new(0, head.Size.Y / 2 + 0.9, 0) end
		local root = m:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root then return root.Position + Vector3.new(0, 3.4, 0) end
	end
	return at + Vector3.new(0, 1.2, 0)
end

function HP.number(at: Vector3, amount: number, crit: boolean, model: Instance?)
	local key: Instance = if typeof(model) == "Instance" then model :: Instance else workspace.Terrain
	local now = os.clock()
	local p = pops[key]
	if p and p.att.Parent and now - p.last <= HP.STACK and typeof(model) == "Instance" then
		-- the same target again, soon: one running total (a crit in the run turns it red)
		p.total += amount; p.crit = p.crit or crit; p.last = now
	else
		local cam = workspace.CurrentCamera
		local side = if cam then cam.CFrame.RightVector * rng:NextNumber(-0.7, 0.7) else Vector3.zero
		local a = Instance.new("Attachment")
		a.Name = "HitPop"; a.WorldPosition = anchor(model, at); a.Parent = workspace.Terrain
		local bb = Instance.new("BillboardGui")
		bb.Name = "HitPop"; bb.AlwaysOnTop = true; bb.LightInfluence = 0; bb.Adornee = a; bb.ResetOnSpawn = false
		bb.SizeOffset = Vector2.new(0, 0.75) -- (lifted by most of its own height off the point: clear of the crosshair)
		bb.Parent = a
		local box = Instance.new("Frame")
		box.Name = "Box"; box.BackgroundTransparency = 1; box.Size = UDim2.fromScale(1, 1)
		box.Parent = bb
		local sc = Instance.new("UIScale"); sc.Parent = box
		p = { att = a, bb = bb, box = box, scale = sc, total = amount, crit = crit, last = now, tok = 0, side = side }
		pops[key] = p :: Pop
		TweenService:Create(a, TweenInfo.new(HP.LIFE + 0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ WorldPosition = a.WorldPosition + Vector3.new(0, 2.2, 0) + side }):Play()
	end
	local pp = p :: Pop
	pp.tok += 1
	draw(pp)
	pp.scale.Scale = if pp.crit then 1.25 else 1.4 -- (a crit's pop x1.4 -> x1.25 with the smaller burst, 11 Dec)
	TweenService:Create(pp.scale, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	fade(pp, pp.tok)
end

return HP
