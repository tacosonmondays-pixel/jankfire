--!strict
-- (gun-models, 3 Dec 2026) the effects a weapon flourish plays (shared/Flourish.luau fx events: a skin's or its wrap's),
-- on a weapon model in first person or on a third-person copy. Cheap: a handful of instances per effect, cleaned up
-- after it. No text or logos.
--   glint { color, n, dur }   n sparkles popping one after another on random spots of the weapon's pieces (Roblox's
--                             own sparkle texture: nothing uploaded). Kintsugi's gold
--   glow  { color, dur, peak } a light on the weapon that swells and fades (the living camos' lava lighting it up)
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local FlourishFx = {}
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local function hex(s: any, fallback: Color3): Color3
	if type(s) ~= "string" then return fallback end
	local ok, c = pcall(Color3.fromHex, s)
	return if ok then c else fallback
end
local function pieces(root: BasePart): { BasePart }
	local out = {}
	local m = root.Parent
	if not m then return out end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d ~= root and d.Transparency < 0.9 then table.insert(out, d) end
	end
	return out
end
local function extent(root: BasePart): number
	local m = root.Parent
	if m and m:IsA("Model") then
		local _, s = m:GetBoundingBox()
		return math.max(s.X, s.Y, s.Z)
	end
	return 1
end

function FlourishFx.play(kind: string, root: BasePart, a: any)
	local args = if type(a) == "table" then a else {}
	if kind == "glint" then
		local list = pieces(root)
		if #list == 0 then return end
		local col = hex(args.color, Color3.fromRGB(255, 184, 32))
		local n = tonumber(args.n) or 5
		local dur = tonumber(args.dur) or 0.5
		local size = extent(root) * 0.09
		for i = 1, n do
			task.delay((i - 1) / math.max(1, n) * dur, function()
				local p = list[math.random(1, #list)]
				if not p.Parent then return end
				local at = Instance.new("Attachment")
				local h = p.Size * 0.45
				at.Position = Vector3.new((math.random() * 2 - 1) * h.X, (math.random() * 2 - 1) * h.Y, (math.random() * 2 - 1) * h.Z)
				at.Parent = p
				local e = Instance.new("ParticleEmitter")
				e.Texture = SPARK
				e.Color = ColorSequence.new(col)
				e.LightEmission = 1
				e.LightInfluence = 0
				e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, size), NumberSequenceKeypoint.new(1, 0) })
				e.Transparency = NumberSequence.new(0.05)
				e.Lifetime = NumberRange.new(0.28, 0.36)
				e.Speed = NumberRange.new(0)
				e.Rotation = NumberRange.new(0, 360)
				e.RotSpeed = NumberRange.new(-90, 90)
				e.Rate = 0
				e.LockedToPart = true
				e.Parent = at
				e:Emit(1)
				Debris:AddItem(at, 0.6)
			end)
		end
	elseif kind == "glow" then
		local l = Instance.new("PointLight")
		l.Color = hex(args.color, Color3.fromRGB(255, 106, 26))
		l.Range = math.max(2, extent(root) * 2.2)
		l.Brightness = 0
		l.Shadows = false
		l.Parent = root
		local dur = tonumber(args.dur) or 0.7
		local peak = tonumber(args.peak) or 2
		local up = TweenService:Create(l, TweenInfo.new(dur * 0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = peak })
		local down = TweenService:Create(l, TweenInfo.new(dur * 0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Brightness = 0 })
		up.Completed:Once(function() down:Play() end)
		up:Play()
		Debris:AddItem(l, dur + 0.3)
	end
end

return FlourishFx
