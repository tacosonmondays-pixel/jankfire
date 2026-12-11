-- XMAS THUMB builder (11 Dec 2026; the owner: "We need a christmas style thumbail too!" / "we render it in studio").
-- A throwaway set at the Arctic Cabin's frozen pond: faceless block R15s posed from mocap frames (Kevin Iglesias FREE
-- soldier clips, Quaternius UAL CC0, the owner's Mixamo flying kick), our weapons with Christmas wraps (no gun hats: on
-- the rifle the hat read as a second head), chunky decor, a blue-hour look through HubLook.preview. Lives only in
-- workspace.XmasThumb while a picture is taken; XT.clear() removes it and puts the saved look back. Never saved.
-- Use (edit mode, holding the Studio lock): put this in a ModuleScript, _G.XT = require(module:Clone()), destroy the
-- module, XT.scene("D") (the final take; A-C are the critic rounds before it), take the 6 tiles (XT.tile(yaw, pitch, 40)
-- for yaw -20/0/20 x pitch 8/-8, one screen_capture each), XT.clear(), then stitch: py xmas_thumb_stitch.py spec.json out.png
-- (xmas_thumb_spec.json). The 969x764 Studio view at FOV 40 tiles a 1920x1080 frame at vertical FOV 55 with no gaps.
-- The game icon: XT.icon("C") (comp 3, the owner's pick; "D" is the critics' wide take), wait about 3 s (the wrap's
-- pictures stream in: a capture straight after the build shows the gun's bare paint), one screen_capture, XT.clear();
-- xmas_icon_cut.py makes the 512 square.
local RS, SS = game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local Shared = RS:WaitForChild("Jankfire")
local function fresh(name) return require((Shared:FindFirstChild(name)):Clone()) end -- (HubLook only: reads its own attributes)
local function mod(name) return require(Shared:FindFirstChild(name)) end -- (WeaponModels/GunHats find their data by script.Parent)
local POSES = {
	hero_run = {
		Head = CFrame.new(0,0,0,0.7869,-0.0463,0.6154,0.0407,0.9989,0.0232,-0.6158,0.0068,0.7879),
		LeftFoot = CFrame.new(0,0,0,0.9981,0.0613,-0.0099,-0.0598,0.9922,0.1096,0.0165,-0.1088,0.9939),
		LeftHand = CFrame.new(0,0,0,-0.5778,-0.0301,0.8156,0.2254,0.9546,0.1949,-0.7845,0.2964,-0.5448),
		LeftLowerArm = CFrame.new(0,0,0,0.9999,-0.0158,0.0036,0.0104,0.4542,-0.8909,0.0124,0.8908,0.4543),
		LeftLowerLeg = CFrame.new(0,0,0,0.9952,-0.0647,-0.0737,0.0974,0.5634,0.8204,-0.0116,-0.8236,0.5670),
		LeftUpperArm = CFrame.new(0,0,0,0.7367,0.4056,-0.5411,-0.6393,0.6785,-0.3618,0.2204,0.6124,0.7592),
		LeftUpperLeg = CFrame.new(0,0,0,0.9744,0.1672,-0.1506,-0.1426,0.9766,0.1612,0.1740,-0.1356,0.9754),
		LowerTorso = CFrame.new(0.0006,-0.1888,0,0.9733,-0.0549,0.2227,0.0385,0.9962,0.0776,-0.2262,-0.0669,0.9718),
		RightFoot = CFrame.new(0,0,0,0.9949,-0.0337,-0.0947,0.0176,0.9860,-0.1659,0.0990,0.1635,0.9816),
		RightHand = CFrame.new(0,0,0,0.7894,-0.3239,-0.5214,0.1968,0.9382,-0.2848,0.5815,0.1222,0.8044),
		RightLowerArm = CFrame.new(0,0,0,0.9998,0.0198,-0.0078,-0.0125,0.2475,-0.9688,-0.0172,0.9687,0.2477),
		RightLowerLeg = CFrame.new(0,0,0,0.9959,0.0742,0.0518,-0.0902,0.7731,0.6279,0.0065,-0.6300,0.7766),
		RightUpperArm = CFrame.new(0,0,0,0.4781,-0.2011,0.8550,0.5632,0.8172,-0.1227,-0.6740,0.5402,0.5039),
		RightUpperLeg = CFrame.new(0,0,0,0.9820,-0.1479,-0.1172,0.0042,0.6379,-0.7701,0.1887,0.7558,0.6271),
		UpperTorso = CFrame.new(0,0,0,0.9837,0.0132,-0.1794,0.0175,0.9855,0.1685,0.1790,-0.1689,0.9692),
	},
	hero_slide = {
		Head = CFrame.new(0,0,0,0.7869,-0.0463,0.6154,0.0407,0.9989,0.0232,-0.6158,0.0068,0.7879),
		LeftFoot = CFrame.new(0,0,0,0.8382,0.5028,-0.2113,-0.5133,0.8582,0.0064,0.1846,0.1030,0.9774),
		LeftHand = CFrame.new(0,0,0,-0.5778,-0.0301,0.8156,0.2254,0.9546,0.1949,-0.7845,0.2964,-0.5448),
		LeftLowerArm = CFrame.new(0,0,0,0.9999,-0.0158,0.0036,0.0104,0.4542,-0.8909,0.0124,0.8908,0.4543),
		LeftLowerLeg = CFrame.new(0,0,0,0.6369,-0.6401,-0.4297,0.0002,-0.5572,0.8304,-0.7710,-0.5289,-0.3548),
		LeftUpperArm = CFrame.new(0,0,0,0.7367,0.4056,-0.5411,-0.6393,0.6785,-0.3618,0.2204,0.6124,0.7592),
		LeftUpperLeg = CFrame.new(0,0,0,0.6452,0.6398,-0.4176,-0.6427,0.1589,-0.7495,-0.4131,0.7519,0.5137),
		LowerTorso = CFrame.new(0.0071,-2.0773,0.0048,0.9962,0.0354,0.0802,0.0663,0.2938,-0.9536,-0.0573,0.9552,0.2903),
		RightFoot = CFrame.new(0,0,0,0.9580,-0.1780,0.2246,-0.0002,0.7833,0.6216,-0.2866,-0.5956,0.7504),
		RightHand = CFrame.new(0,0,0,0.7894,-0.3239,-0.5214,0.1968,0.9382,-0.2848,0.5815,0.1222,0.8044),
		RightLowerArm = CFrame.new(0,0,0,0.9998,0.0198,-0.0078,-0.0125,0.2475,-0.9688,-0.0172,0.9687,0.2477),
		RightLowerLeg = CFrame.new(0,0,0,0.9918,0.0654,-0.1100,0.0001,0.8591,0.5118,0.1280,-0.5076,0.8520),
		RightUpperArm = CFrame.new(0,0,0,0.4781,-0.2011,0.8550,0.5632,0.8172,-0.1227,-0.6740,0.5402,0.5039),
		RightUpperLeg = CFrame.new(0,0,0,0.9967,-0.0780,0.0221,0.0781,0.8515,-0.5185,0.0216,0.5185,0.8548),
		UpperTorso = CFrame.new(0,0,0,0.9837,0.0132,-0.1794,0.0175,0.9855,0.1685,0.1790,-0.1689,0.9692),
	},
	hit_air = {
		Head = CFrame.new(0,0,0,0.9955,-0.0743,-0.0583,0.0753,0.2529,0.9646,-0.0569,-0.9646,0.2573),
		LeftFoot = CFrame.new(0,0,0,0.9184,0.1869,-0.3488,0.0348,0.8398,0.5417,0.3942,-0.5097,0.7648),
		LeftHand = CFrame.new(0,0,0,0.9850,0.1202,0.1235,-0.1125,0.9914,-0.0672,-0.1305,0.0523,0.9901),
		LeftLowerArm = CFrame.new(0,0,0,0.0038,0.2764,0.9610,0.1993,0.9416,-0.2715,-0.9799,0.1926,-0.0515),
		LeftLowerLeg = CFrame.new(0,0,0,0.8464,-0.5223,0.1038,0.0002,0.1953,0.9807,-0.5326,-0.8301,0.1655),
		LeftUpperArm = CFrame.new(0,0,0,-0.4662,0.6492,-0.6010,-0.8168,-0.0548,0.5744,0.3399,0.7587,0.5558),
		LeftUpperLeg = CFrame.new(0,0,0,0.7702,0.5171,-0.3734,-0.5197,0.1693,-0.8374,-0.3698,0.8390,0.3991),
		LowerTorso = CFrame.new(-0.0016,-0.1454,-0.2033,0.9731,-0.0215,-0.2295,-0.2033,0.3895,-0.8983,0.1086,0.9208,0.3746),
		RightFoot = CFrame.new(0,0,0,0.9663,-0.1800,0.1840,0.1073,0.9315,0.3475,-0.2339,-0.3161,0.9195),
		RightHand = CFrame.new(0,0,0,0.9637,-0.2150,-0.1584,0.1851,0.9654,-0.1838,0.1924,0.1478,0.9701),
		RightLowerArm = CFrame.new(0,0,0,-0.3125,-0.2082,-0.9268,-0.0411,0.9777,-0.2058,0.9490,-0.0262,-0.3141),
		RightLowerLeg = CFrame.new(0,0,0,0.9603,0.2418,-0.1389,0.0002,0.4974,0.8675,0.2789,-0.8331,0.4776),
		RightUpperArm = CFrame.new(0,0,0,-0.4489,-0.2564,0.8560,0.8534,0.1613,0.4957,-0.2651,0.9530,0.1464),
		RightUpperLeg = CFrame.new(0,0,0,0.9709,-0.2326,0.0579,0.2330,0.8589,-0.4561,0.0563,0.4563,0.8880),
		UpperTorso = CFrame.new(0,0,0,0.9948,-0.0767,0.0676,0.0138,0.7561,0.6544,-0.1013,-0.6500,0.7532),
	},
	kick_air = {
		Head = CFrame.new(0,0,0,0.3978,-0.2042,0.8944,0.4550,0.8905,0.0010,-0.7967,0.4065,0.4472),
		LeftFoot = CFrame.new(0,0,0,0.9352,-0.3475,-0.0681,0.3540,0.9200,0.1683,0.0042,-0.1815,0.9834),
		LeftHand = CFrame.new(0,0,0,0.9352,0.3419,-0.0921,-0.3527,0.8768,-0.3268,-0.0310,0.3381,0.9406),
		LeftLowerArm = CFrame.new(0,0,0,1,0,0,0,0.8698,-0.4933,0,0.4933,0.8698),
		LeftLowerLeg = CFrame.new(0,0,0,0.9854,0.1699,0.0084,-0.1033,0.5585,0.8230,0.1352,-0.8119,0.5680),
		LeftUpperArm = CFrame.new(0,0,0,0.1719,0.9753,0.1388,-0.8501,0.2181,-0.4794,-0.4979,-0.0356,0.8665),
		LeftUpperLeg = CFrame.new(0,0,0,0.6883,0.6081,-0.3957,-0.5093,0.0165,-0.8605,-0.5167,0.7937,0.3211),
		LowerTorso = CFrame.new(0.0032,0.9370,0.3831,0.2579,0.2948,-0.9201,-0.4928,0.8593,0.1371,0.8310,0.4181,0.3669),
		RightFoot = CFrame.new(0,0,0,0.8407,0.2072,0.5004,-0.3997,0.8608,0.3151,-0.3654,-0.4649,0.8064),
		RightHand = CFrame.new(0,0,0,0.9762,-0.1186,-0.1814,0.0045,0.8480,-0.5300,0.2166,0.5166,0.8284),
		RightLowerArm = CFrame.new(0,0,0,1,0,0,0,0.0777,-0.9970,0,0.9970,0.0777),
		RightLowerLeg = CFrame.new(0,0,0,0.9968,-0.0637,0.0483,-0.0752,-0.5441,0.8356,-0.0270,-0.8366,-0.5472),
		RightUpperArm = CFrame.new(0,0,0,0.1285,-0.9669,0.2206,0.5043,-0.1279,-0.8540,0.8539,0.2210,0.4712),
		RightUpperLeg = CFrame.new(0,0,0,0.6988,-0.2884,-0.6546,-0.5360,0.3949,-0.7462,0.4737,0.8723,0.1214),
		UpperTorso = CFrame.new(0,0,0,0.7819,-0.5723,-0.2473,0.6058,0.6039,0.5180,-0.1471,-0.5548,0.8189),
	},
	throw = {
		Head = CFrame.new(0,0,0,0.9051,-0.0415,0.4232,-0.0512,0.9773,0.2055,-0.4221,-0.2077,0.8824),
		LeftFoot = CFrame.new(0,0,0,0.9276,-0.1847,0.3248,0.2230,0.9711,-0.0847,-0.2998,0.1510,0.9420),
		LeftHand = CFrame.new(0,0,0,0.9994,-0.0246,-0.0234,0.0225,0.9960,-0.0867,0.0254,0.0862,0.9960),
		LeftLowerArm = CFrame.new(0,0,0,0.9975,-0.0499,-0.0496,-0.0021,0.6841,-0.7294,0.0703,0.7277,0.6823),
		LeftLowerLeg = CFrame.new(0,0,0,0.9834,-0.1118,0.1433,0.0001,0.7890,0.6144,-0.1817,-0.6041,0.7759),
		LeftUpperArm = CFrame.new(0,0,0,0.2099,0.8120,-0.5445,-0.9644,0.2637,0.0215,0.1611,0.5206,0.8385),
		LeftUpperLeg = CFrame.new(0,0,0,0.9207,0.3858,-0.0589,-0.3862,0.8789,-0.2799,-0.0562,0.2804,0.9582),
		LowerTorso = CFrame.new(0.0126,-0.2657,0.1914,0.8640,-0.1602,-0.4774,0.0264,0.9612,-0.2747,0.5029,0.2248,0.8346),
		RightFoot = CFrame.new(0,0,0,0.8012,0.2781,0.5299,-0.0598,0.9182,-0.3915,-0.5954,0.2820,0.7523),
		RightHand = CFrame.new(0,0,0,0.9408,0.0783,-0.3298,-0.1687,0.9520,-0.2552,0.2940,0.2957,0.9089),
		RightLowerArm = CFrame.new(0,0,0,0.9467,-0.2684,-0.1784,-0.0148,0.5168,-0.8560,0.3219,0.8129,0.4853),
		RightLowerLeg = CFrame.new(0,0,0,0.7963,0.4406,-0.4145,0.0002,0.6851,0.7285,0.6049,-0.5802,0.5455),
		RightUpperArm = CFrame.new(0,0,0,-0.0268,-0.8653,-0.5005,0.9957,-0.0673,0.0630,-0.0882,-0.4966,0.8635),
		RightUpperLeg = CFrame.new(0,0,0,0.8739,-0.4845,-0.0406,0.4842,0.8597,0.1627,-0.0440,-0.1618,0.9858),
		UpperTorso = CFrame.new(0,0,0,0.9725,-0.0246,-0.2314,0.0217,0.9997,-0.0150,0.2317,0.0096,0.9727),
	},
}
local XT = {}
XT.POSES = POSES
XT.LOOK = {
	Lighting = { Ambient = Color3.fromRGB(58, 66, 96), OutdoorAmbient = Color3.fromRGB(84, 98, 138), Brightness = 1.4,
		ExposureCompensation = 0.2, EnvironmentDiffuseScale = 0.5, EnvironmentSpecularScale = 0.5,
		ClockTime = 18.35, GeographicLatitude = 30, ColorShift_Top = Color3.fromRGB(255, 176, 128),
		FogColor = Color3.fromRGB(64, 78, 118), FogStart = 260, FogEnd = 1600 },
	Atmosphere = { Density = 0.36, Offset = 0.12, Haze = 1.7, Glare = 0.4, Color = Color3.fromRGB(108, 128, 192), Decay = Color3.fromRGB(236, 150, 116) },
	Bloom = { Intensity = 0.5, Size = 22, Threshold = 1.35 },
	ColorCorrection = { Brightness = 0.02, Contrast = 0.14, Saturation = 0.1, TintColor = Color3.fromRGB(230, 236, 255) },
	SunRays = { Intensity = 0.04 },
}
function XT.look(on)
	local H = fresh("HubLook")
	H.looks.xthumb = XT.LOOK -- (both ways: preview(false) restores only the properties its copy's looks name)
	return H.preview(if on then "xthumb" else false)
end
local function hex(s) return Color3.fromHex(s) end
local function quiet(p)
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
end
local function part(parent, shape, size, cf, color, mat)
	local p = Instance.new("Part")
	p.Shape = shape or Enum.PartType.Block
	p.Size = size; p.CFrame = cf; p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
	quiet(p); p.Parent = parent
	return p
end
local function rod(parent, a, b, r, color, mat)
	return part(parent, Enum.PartType.Cylinder, Vector3.new((b - a).Magnitude, r * 2, r * 2), CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), color, mat)
end

-- bodies: the rig's joints (Motor6D or AnimationConstraint), walked from the root: part = parent * C0 * pose * C1^-1
local ORDER = { "LowerTorso", "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm",
	"RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot" }
local GROUP = { Head = 1, LeftHand = 1, RightHand = 1, UpperTorso = 2, LowerTorso = 3,
	LeftUpperArm = 2, LeftLowerArm = 2, RightUpperArm = 2, RightLowerArm = 2 }
function XT.body(parent, f)
	local m = SS:FindFirstChild("JankAnimRig"):Clone()
	m.Name = f.name or "Figure"
	for _, d in m:GetDescendants() do
		if d:IsA("BodyColors") or d:IsA("Decal") or d:IsA("Script") or d:IsA("LocalScript") then d:Destroy() end
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None; hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff end
	local headPart = m:FindFirstChild("Head") -- (faceless: the rig's head wears its face as the MeshPart's TextureID)
	if headPart and headPart:IsA("MeshPart") then headPart.TextureID = "" end
	for _, d in (headPart and headPart:GetDescendants() or {}) do if d:IsA("Texture") or d:IsA("SurfaceAppearance") then d:Destroy() end end
	local root = m:FindFirstChild("HumanoidRootPart")
	root.Transparency = 1
	local pose = POSES[f.pose] or {}
	local W = { HumanoidRootPart = f.cf * CFrame.new(0, (hum and hum.HipHeight or 2) + root.Size.Y / 2, 0) }
	local J = {}
	for _, d in m:GetDescendants() do
		if d:IsA("Motor6D") and d.Part1 then J[d.Part1.Name] = { P0 = d.Part0, C0 = d.C0, C1 = d.C1 }
		elseif d:IsA("AnimationConstraint") and d.Attachment0 and d.Attachment1 then
			J[d.Attachment1.Parent.Name] = { P0 = d.Attachment0.Parent, C0 = d.Attachment0.CFrame, C1 = d.Attachment1.CFrame }
		end
	end
	for _, name in ORDER do
		local j = J[name]
		if j and j.P0 and W[j.P0.Name] then W[name] = W[j.P0.Name] * j.C0 * (pose[name] or CFrame.identity) * j.C1:Inverse() end
	end
	for _, d in m:GetDescendants() do if d:IsA("JointInstance") or d:IsA("Constraint") then d:Destroy() end end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			quiet(d); d.CastShadow = true
			if W[d.Name] then d.CFrame = W[d.Name] end
			if d.Name ~= "HumanoidRootPart" then d.Color = f.colors[GROUP[d.Name] or 3]; d.Material = Enum.Material.SmoothPlastic end
		end
	end
	m.Parent = parent
	return m
end
-- a gun hat (GunHats template) grown to sit on an avatar's head
function XT.headHat(m, id, tilt)
	local head = m:FindFirstChild("Head")
	if not head then return end
	local cf = head.CFrame * CFrame.new(0, head.Size.Y / 2 - 0.12, 0) * CFrame.Angles(0, 0, math.rad(tilt or 0))
	local hat = mod("GunHats").make(id, cf, 1, nil)
	if not hat then return end
	local _, sz = hat:GetBoundingBox()
	hat:ScaleTo(hat:GetScale() * head.Size.X * 1.12 / math.max(sz.X, sz.Z))
	hat:PivotTo(cf)
	for _, d in hat:GetDescendants() do if d:IsA("BasePart") then quiet(d) end end
	hat.Parent = m
	return hat
end
-- a weapon in the right hand (VictoryScene's arm)
local HAND_K = 5.4 -- (a fifth over the held size: the gun reads at thumbnail size)
function XT.arm(m, wid, wrap, gunhat)
	local WM, GH = mod("WeaponModels"), mod("GunHats")
	local hand = m:FindFirstChild("RightHand")
	local w = WM.build(wid, HAND_K, nil)
	if not w or not w.PrimaryPart then return nil end
	w.Name = "Weapon"
	local grip = w.PrimaryPart:FindFirstChild("Grip")
	w:PivotTo(hand.CFrame * CFrame.new(0, -hand.Size.Y * 0.35, 0) * CFrame.Angles(-math.pi / 2, 0, 0) * CFrame.new(-(if grip then grip.Position else Vector3.zero)))
	if wrap then pcall(WM.wrap, w, wrap) end
	if gunhat then pcall(GH.attach, w, wid, gunhat, HAND_K, true, GH.THIRD) end
	for _, d in w:GetDescendants() do if d:IsA("BasePart") then quiet(d); d.CastShadow = true end end
	w.Parent = m
	return w
end
function XT.muzzle(w)
	local a = w:FindFirstChild("Muzzle", true)
	return if a then a.WorldCFrame else nil
end

-- decor (chunky: few big rounded shapes)
local BULB = { hex("ff4d4d"), hex("ffd27a"), hex("7dff9a"), hex("fff4dc"), hex("6fb6ff") }
function XT.lights(parent, a, b, sag, gap, size, glow)
	local n = math.max(2, math.floor((b - a).Magnitude / gap))
	local prev = a
	for i = 0, n do
		local t = i / n
		local p = a:Lerp(b, t) - Vector3.new(0, sag * 4 * t * (1 - t), 0)
		if i > 0 then rod(parent, prev, p, 0.05, hex("1c1f26")) end
		local c, s = BULB[(i % #BULB) + 1], size or 0.5
		local bulb = part(parent, Enum.PartType.Ball, Vector3.new(s, s * 1.3, s), CFrame.new(p - Vector3.new(0, s * 0.6, 0)), c, Enum.Material.Neon)
		if glow and i % 3 == 0 then
			local l = Instance.new("PointLight"); l.Color = c; l.Range = 8; l.Brightness = 1; l.Shadows = false; l.Parent = bulb
		end
		prev = p
	end
end
function XT.present(parent, cf, size, box, ribbon)
	part(parent, nil, size, cf * CFrame.new(0, size.Y / 2, 0), box)
	local r = math.min(size.X, size.Z) * 0.16
	part(parent, nil, Vector3.new(size.X + 0.06, size.Y + 0.06, r), cf * CFrame.new(0, size.Y / 2, 0), ribbon)
	part(parent, nil, Vector3.new(r, size.Y + 0.06, size.Z + 0.06), cf * CFrame.new(0, size.Y / 2, 0), ribbon)
	local top = cf * CFrame.new(0, size.Y + r * 0.6, 0)
	for _, s in { -1, 1 } do
		part(parent, Enum.PartType.Ball, Vector3.new(r * 2.6, r * 1.6, r * 1.4), top * CFrame.Angles(0, 0, math.rad(28 * s)) * CFrame.new(s * r * 1.2, 0, 0), ribbon)
	end
end
function XT.cane(parent, base, h, r)
	local seg, cols = h / 10, { hex("f4efe6"), hex("c8202c") }
	for i = 0, 9 do
		part(parent, Enum.PartType.Cylinder, Vector3.new(seg + 0.02, r * 2, r * 2), base * CFrame.new(0, seg * (i + 0.5), 0) * CFrame.Angles(0, 0, math.pi / 2), cols[(i % 2) + 1])
	end
	local R = r * 2.6
	local c = base * CFrame.new(R, h, 0)
	for i = 0, 7 do
		local a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8
		local p0 = (c * CFrame.new(-R * math.cos(a0), R * math.sin(a0), 0)).Position
		local p1 = (c * CFrame.new(-R * math.cos(a1), R * math.sin(a1), 0)).Position
		rod(parent, p0, p1, r, cols[(i % 2) + 1])
		part(parent, Enum.PartType.Ball, Vector3.one * r * 2, CFrame.new(p1), cols[(i % 2) + 1])
	end
end
-- a flat five-pointed star: each point two right-angled wedges, a disc over the middle
function XT.star(parent, cf, R, color)
	local r = R * 0.45
	local c36, s36 = math.cos(math.rad(36)), math.sin(math.rad(36))
	local depth = R * 0.25
	for i = 0, 4 do
		local a = math.rad(90 + 72 * i)
		local up = Vector3.new(math.cos(a), math.sin(a), 0)
		for _, s in { -1, 1 } do
			local out = Vector3.new(-math.sin(a), math.cos(a), 0) * s
			local foot, h, d = up * r * c36, R - r * c36, r * s36
			local zv = -out
			local w = Instance.new("WedgePart")
			w.Size = Vector3.new(depth, h, d)
			w.CFrame = cf * CFrame.fromMatrix(foot + up * h / 2 + out * d / 2, up:Cross(zv), up, zv)
			w.Color = color; w.Material = Enum.Material.Neon
			quiet(w); w.Parent = parent
		end
	end
	part(parent, Enum.PartType.Cylinder, Vector3.new(depth, r * 2, r * 2), cf * CFrame.Angles(0, math.pi / 2, 0), color, Enum.Material.Neon)
end
-- still snow (the same flakes in every tile of a stitched picture)
function XT.snow(parent, cf, size, n)
	local rng = Random.new(23)
	for i = 1, n do
		local p = cf * CFrame.new(rng:NextNumber(-0.5, 0.5) * size.X, rng:NextNumber(-0.5, 0.5) * size.Y, rng:NextNumber(-0.5, 0.5) * size.Z)
		local fl = part(parent, Enum.PartType.Ball, Vector3.one * rng:NextNumber(0.12, 0.28), p, Color3.fromRGB(232, 238, 252))
		fl.Transparency = rng:NextNumber(0.1, 0.4); fl.CastShadow = false
	end
end
function XT.lamp(parent, at, color, range, bright, shadows)
	local p = part(parent, nil, Vector3.one * 0.2, CFrame.new(at), color)
	p.Transparency = 1
	local l = Instance.new("PointLight"); l.Color = color; l.Range = range; l.Brightness = bright; l.Shadows = shadows == true
	l.Parent = p
	return p
end
-- the shot: a tight flash at the barrel's real tip (farthest weapon corner along the shot), a soft cross, a tapered tracer
function XT.shot(parent, mz, to, w)
	local dir = (to - mz.Position).Unit
	local tip = mz.Position
	if w then
		local best = -math.huge
		for _, d in w:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then
				local e = d.Size / 2
				for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
					local k = (d.CFrame * Vector3.new(e.X * sx, e.Y * sy, e.Z * sz) - mz.Position):Dot(dir)
					if k > best then best = k end
				end end end
			end
		end
		tip = mz.Position + dir * best
	end
	local c = CFrame.lookAt(tip, tip + dir)
	for i = 0, 3 do
		local b = part(parent, nil, Vector3.new(0.07, if i % 2 == 0 then 1.1 else 0.7, 0.07), c * CFrame.new(0, 0, -0.3) * CFrame.Angles(0, 0, math.rad(45 * i + 22)), hex("fff2b0"), Enum.Material.Neon)
		b.CastShadow = false; b.Transparency = 0.25
	end
	part(parent, nil, Vector3.new(0.12, 0.12, 1.6), c * CFrame.new(0, 0, -0.8), hex("fff2b0"), Enum.Material.Neon).CastShadow = false
	local o = part(parent, Enum.PartType.Ball, Vector3.one * 0.75, c * CFrame.new(0, 0, -0.35), hex("ffb347"), Enum.Material.Neon); o.Transparency = 0.3; o.CastShadow = false
	part(parent, Enum.PartType.Ball, Vector3.one * 0.45, c * CFrame.new(0, 0, -0.3), hex("fff6d0"), Enum.Material.Neon).CastShadow = false
	local a, b = tip + dir * 1.2, to - dir * 0.9
	rod(parent, a, b, 0.05, hex("fffbe8"), Enum.Material.Neon).CastShadow = false
	local s = rod(parent, a + dir * 0.6, b, 0.13, hex("ffd27a"), Enum.Material.Neon); s.Transparency = 0.62; s.CastShadow = false
	XT.lamp(parent, tip + dir * 0.5, hex("ffb35a"), 10, 2.2)
	return tip, dir
end
-- the hit: one clean star facing the lens where the tracer meets him
function XT.impact(parent, p, toward, camPos)
	local q = p + (toward - p).Unit * 0.6
	local face = CFrame.lookAt(q, camPos)
	part(parent, Enum.PartType.Ball, Vector3.one * 0.75, CFrame.new(q), hex("fff6d0"), Enum.Material.Neon).CastShadow = false
	local h = part(parent, Enum.PartType.Ball, Vector3.one * 1.4, CFrame.new(q), hex("ffd27a"), Enum.Material.Neon); h.Transparency = 0.65; h.CastShadow = false
	for i = 0, 5 do
		local len = if i % 2 == 0 then 1.0 else 0.6
		part(parent, nil, Vector3.new(0.08, len, 0.04), face * CFrame.Angles(0, 0, math.rad(60 * i + 15)) * CFrame.new(0, len / 2 + 0.3, 0), hex("fff2c0"), Enum.Material.Neon).CastShadow = false
	end
	XT.lamp(parent, q + (camPos - q).Unit * 1.2, hex("ffd27a"), 8, 1.6)
end
function XT.burst(parent, at, n, R)
	local rng = Random.new(11)
	for i = 1, n do
		local d = rng:NextUnitVector()
		local c = if i % 4 == 0 then hex("ffd27a") else hex("eef3ff")
		part(parent, Enum.PartType.Ball, Vector3.one * rng:NextNumber(0.18, 0.42), CFrame.new(at + d * rng:NextNumber(0.6, R)), c, if i % 4 == 0 then Enum.Material.Neon else Enum.Material.SmoothPlastic)
	end
end

XT.FOLDER = "XmasThumb"
function XT.clear()
	local f = workspace:FindFirstChild(XT.FOLDER)
	if f then f:Destroy() end
	workspace.CurrentCamera.FieldOfView = 70
	return XT.look(false)
end
function XT.ground(x, z)
	local p = RaycastParams.new()
	p.FilterType = Enum.RaycastFilterType.Exclude
	p.FilterDescendantsInstances = { workspace:FindFirstChild(XT.FOLDER) }
	local r = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -1400, 0), p)
	return if r then r.Position.Y else 0
end

-- the scene: the Arctic Cabin's frozen pond (arena space: x east, z south toward the lens, north = -z)
XT.O = Vector3.new(0, 0, -54000)
local function at(x, z, up) return XT.O + Vector3.new(x, up or 0, z) end -- (the ice and the snow round it are at y 0)
local function facing(pos, to, yaw)
	local d = Vector3.new(to.X - pos.X, 0, to.Z - pos.Z)
	return CFrame.lookAt(pos, pos + d) * CFrame.Angles(0, math.rad(yaw or 0), 0)
end
-- the island pine (one piece of a merged forest mesh, so measured off a capture): trunk on the island at (0, 50),
-- island top y 1, crown from y 11 (radius 9.5) to a point at y 38
XT.TREE = { x = 0, z = 50, y0 = 1, crown0 = 11, top = 38, R = 9.5 }
local function crownR(h) local T = XT.TREE; return T.R * math.clamp((T.top - h) / (T.top - T.crown0), 0, 1) end
-- PREVIEW_FOV: one capture of the 969x764 viewport at this vertical fov holds the whole 16:9 frame at fov 55 in its
-- middle 546 rows (crop for a preview; the final is stitched from tiles at fov 40)
XT.PREVIEW_FOV = 72.2
-- after critic round 1 (art 5, player 6): the shooter and the elf big and side by side across the frame, the gun
-- turned onto the elf, no third player, low lens, lights only on the people
XT.TAKES = {
	A = { hero = { -4, 80 }, vic = { 6, 79, 2.6 }, cam = { 0, 2.4, 90 }, look = { 0, 14.6, 50 } },
	B = { hero = { -4.5, 77.5 }, vic = { 6.5, 81.5, 2.2 }, cam = { 0, 2.4, 90 }, look = { 0, 14.6, 50 } },
	-- after critic round 2 (player 7.5, art 6.5): a small elf nearer the lens turned to us, the shooter nearer, the lens tilted up for the star
	C = { hero = { -4.5, 79.5 }, vic = { 3.8, 83, 1.6 }, vicScale = 0.8, hitYaw = 35, cam = { 0, 2.4, 90 }, look = { 0, 16.2, 50 } },
	-- after critic round 3 (player 8, art 7.5): the elf turned further to the lens (the final render, round 4)
	D = { hero = { -4.5, 79.5 }, vic = { 3.8, 83, 1.6 }, vicScale = 0.8, hitYaw = 60, cam = { 0, 2.4, 90 }, look = { 0, 16.2, 50 } },
}
-- turn a body round its root so its gun's barrel (Grip -> Muzzle, seen from above) points at a target
function XT.aimAt(m, gun, target)
	local root = m:FindFirstChild("HumanoidRootPart")
	for _ = 1, 3 do
		local mz, gp = gun:FindFirstChild("Muzzle", true), gun:FindFirstChild("Grip", true)
		if not (mz and gp and root) then return end
		local a, b = gp.WorldPosition, mz.WorldPosition
		local d = math.atan2(target.X - b.X, target.Z - b.Z) - math.atan2(b.X - a.X, b.Z - a.Z)
		local p = root.Position
		m:PivotTo(CFrame.new(p) * CFrame.Angles(0, d, 0) * CFrame.new(-p) * m:GetPivot())
	end
end
function XT.cam(c, l, fov)
	local cam = workspace.CurrentCamera
	cam.FieldOfView = fov or XT.PREVIEW_FOV
	cam.CFrame = CFrame.lookAt(at(c[1], c[3], c[2]), at(l[1], l[3], l[2])) -- ({x, height, z})
	local f = workspace:FindFirstChild(XT.FOLDER)
	if f then f:SetAttribute("CamCF", cam.CFrame) end
	return cam.CFrame
end
function XT.scene(take, over)
	local T = table.clone(XT.TAKES[take or "D"] or XT.TAKES.D)
	for k, v in (over or {}) do T[k] = v end
	local old = workspace:FindFirstChild(XT.FOLDER)
	if old then old:Destroy() end
	local f = Instance.new("Folder"); f.Name = XT.FOLDER
	local notes = {}
	local camPos = XT.O + Vector3.new(T.cam[1], T.cam[2], T.cam[3])
	local heroAt, hitAt = at(T.hero[1], T.hero[2]), at(T.vic[1], T.vic[2], T.vic[3])
	local hero = XT.body(f, { name = "Hero", pose = "hero_run", cf = facing(heroAt, hitAt), colors = { hex("c98e64"), hex("b3262e"), hex("2a2f3a") } })
	XT.headHat(hero, "santa", -8)
	local gun = XT.arm(hero, "ar", "xcane", nil) -- (no gun hat: on the rifle it read as a second head)
	local hit = XT.body(f, { name = "Hit", pose = "hit_air", cf = facing(hitAt, heroAt, T.hitYaw), colors = { hex("8d5a3c"), hex("2f7d4c"), hex("1d4630") } })
	if T.vicScale then hit:ScaleTo(T.vicScale) end
	XT.headHat(hit, "elfhat", 12)
	local chest = hit:FindFirstChild("UpperTorso").Position
	if gun then XT.aimAt(hero, gun, chest) else table.insert(notes, "no gun") end
	local TR = XT.TREE
	local trunk = at(TR.x, TR.z, 0)
	local rng = Random.new(7)
	local cols = { hex("c8202c"), hex("e8c46a"), hex("f4efe6"), hex("c8202c"), hex("3d6fb8") }
	for i = 1, 46 do
		local hh = rng:NextNumber(TR.crown0 + 0.5, TR.top - 4)
		local a = rng:NextNumber(-1.25, 1.25) + math.pi / 2
		local rr = crownR(hh) * 0.9 + 0.2
		local p = trunk + Vector3.new(math.cos(a) * rr, hh, math.sin(a) * rr)
		local b = part(f, Enum.PartType.Ball, Vector3.one * rng:NextNumber(0.8, 1.25), CFrame.new(p), cols[(i % #cols) + 1], if i % 5 == 1 then Enum.Material.Neon else Enum.Material.Glass)
		b.Reflectance = 0.15
	end
	local prev
	for i = 0, 72 do
		local t = i / 72
		local hh = TR.crown0 + 0.5 + t * (TR.top - TR.crown0 - 3)
		local a = t * math.pi * 8 + 0.4
		local rr = crownR(hh) * 0.96 + 0.25
		local p = trunk + Vector3.new(math.cos(a) * rr, hh, math.sin(a) * rr)
		if prev and math.sin(a) > -0.2 then XT.lights(f, prev, p, 0.05, 2, 0.34, false) end
		prev = p
	end
	-- the tree's warmth back: soft warm fills in front of the crown, a bigger brighter star
	for i = 1, 5 do
		local hh = TR.crown0 + i * (TR.top - TR.crown0) / 6
		XT.lamp(f, trunk + Vector3.new(0, hh, crownR(hh) + 1.5), hex("ffcf8a"), 9, 0.7)
	end
	XT.star(f, CFrame.new(trunk + Vector3.new(0, TR.top + 1.8, 0)), 2.7, hex("ffd36b"))
	XT.lamp(f, trunk + Vector3.new(0, TR.top + 1.8, 1.4), hex("ffd27a"), 20, 2.4)
	local pc = { { "c8202c", "e8c46a" }, { "2b4d3d", "f4efe6" }, { "e8c46a", "c8202c" }, { "f4efe6", "3d6fb8" }, { "561520", "e8c46a" } }
	for i, c in pc do
		local a = math.rad(45 + i * 22)
		local p = trunk + Vector3.new(math.cos(a) * 5.2, TR.y0 - 0.1, math.sin(a) * 5.2)
		XT.present(f, CFrame.new(p) * CFrame.Angles(0, rng:NextNumber(-0.6, 0.6), 0), Vector3.new(rng:NextNumber(2, 3.2), rng:NextNumber(1.4, 2.4), rng:NextNumber(2, 3.2)), hex(c[1]), hex(c[2]))
	end
	XT.lights(f, at(-26, 73, 16.5), at(26, 71, 17), 2.6, 3.2, 0.36, false)
	XT.lights(f, at(-34, -3, 13.2), at(34, -3, 13.2), 1.4, 2.4, 0.7, false)
	for _, x in { -14, 6 } do XT.lamp(f, at(x, -8, 5), hex("ffb36b"), 20, 1.2) end
	-- the shot and the hit (no snow puffs on him)
	local mz = gun and XT.muzzle(gun)
	if mz then XT.shot(f, mz, chest, gun) end
	XT.impact(f, chest, mz and mz.Position or heroAt, camPos)
	-- light on the people
	local head = hero:FindFirstChild("Head").Position
	XT.lamp(f, at(T.hero[1] + 1.5, T.hero[2] + 5, 5.5), hex("ffd6a8"), 13, 1.8, true)
	XT.lamp(f, head + Vector3.new(-1.8, 1.2, -2.6), hex("9fc0ff"), 7, 3.2)
	XT.lamp(f, at(T.hero[1] + 2, T.hero[2] - 5, 6), hex("9fc0ff"), 11, 2.2)
	if gun then XT.lamp(f, gun:GetPivot().Position + Vector3.new(0, 0.6, 2.4), hex("fff4e6"), 5, 1.2) end
	XT.lamp(f, at(T.vic[1] + 3, T.vic[2] - 4, 6), hex("9fc0ff"), 9, 1.6)
	XT.lamp(f, at(T.vic[1] - 1, T.vic[2] + 4, 4), hex("e8eeff"), 7, 0.8)
	XT.lamp(f, at(-15, 72, 5), hex("9fb4ff"), 14, 0.6)
	XT.lamp(f, at(16, 72, 5), hex("9fb4ff"), 14, 0.6)
	XT.lamp(f, at(0, 85, 3), hex("c8d8ff"), 18, 0.5)
	-- (the side huts' windows: no glass part to light was found at this site, so the huts keep the dim blue fills)
	XT.snow(f, CFrame.new(at(2, 63, 12)), Vector3.new(64, 24, 34), 400)
	f.Parent = workspace
	table.insert(notes, XT.look(true))
	XT.cam(T.cam, T.look)
	return table.concat(notes, "\n")
end
-- a tile for the stitcher: the saved camera turned (yaw right, pitch up) at fov
function XT.tile(yaw, pitch, fov)
	local f = workspace:FindFirstChild(XT.FOLDER)
	local C = f:GetAttribute("CamCF")
	local y, p = math.rad(yaw), math.rad(pitch)
	local cy, sy, cp, sp = math.cos(y), math.sin(y), math.cos(p), math.sin(p)
	local cam = workspace.CurrentCamera
	cam.FieldOfView = fov
	cam.CFrame = C * CFrame.fromMatrix(Vector3.zero, Vector3.new(cy, 0, sy), Vector3.new(-sy * sp, cp, cy * sp), Vector3.new(-sy * cp, -sp, cy * cp))
	return cam.CFrame
end
-- ===== the GAME ICON (11 Dec 2026, owner: "Thumbnail looks good what about game icon"): 512x512, one subject big ====
-- one capture per take: the 969x764 Studio view's middle 764x764 square at the take's vertical fov, scaled to 512
-- (xmas_icon_cut.py). The set floats LIFT studs over the pond; the camera frames the hat, arms, rifle and flash by
-- itself (fit), and a sky card behind the hero (a SurfaceGui gradient + a soft glow behind the hat) keeps the
-- background clean. Round 2's three compositions (critics: chest-up 6.5/7.5, low with moon 7/6.5, rifle alone 5.5/6)
-- fed take D: low from his left front, glow behind the hat, flash in frame, legs out.
XT.ICONS = {
	-- rounds 3-5 (art 7 / 7.5, player 8 / 8.5): tilted so the barrel rises up-left, a long lens from 15 studs (close up,
	-- the flash near the lens swelled and the hero shrank), rifle 15% bigger, the flash inside with a margin
	D = { yaw = 90, az = -38, dist = 15, h = -2.6, margin = 0.05, tracer = 1.4, glow = 0.965, rings = 40, star = 0.5, back = 20,
		roll = 22, padR = 0.3, gunK = 1.15, outline = false },
	-- comp 3 = round 2's take C, the OWNER'S PICK over the critics ("I prefer comp 3.."): the candy-cane rifle close up in
	-- the shooter's hands, his Santa hat and a Santa gun hat on the rifle, seen low from his right with the lens rolled -22,
	-- over the dark snowy pond at LIFT 40. polish = false is round 2's render; polish keeps that shot and only fixes 64 px
	-- reading: rims behind the rifle and the hat, a deeper jacket red under the bright hat, the night lifted bluer behind
	-- the rifle (a see-through glow card, the pines still show), a white fill on the stripes, the front lamps softer (they
	-- washed the arms pink), joint lines off
	C = { kind = "close", yaw = 90, az = 65, dist = 8, h = -2.2, lookUp = -0.4, lookFwd = 2.0, fov = 40, tracer = 2, camRoll = -22,
		lift = 40, gunHat = "santa", flakes = 140, polish = true, jacket = "4a0f16", front = 0.25, gunFill = 1.3, rimGun = 5,
		rimHat = 3, rimHatUp = 0.8, lowFill = 2, rimJacket = 2, rimGunHat = 3.5, bobble = true,
		wash = { color = "4a6fc4", glow = 0.982, rings = 40, glowSize = 1.25, back = 14 } },
}
XT.LIFT = 70
XT.SKY = { hex("0f1842"), hex("2a4a96"), hex("a6c4ee") } -- (top, middle, bottom of the card)
XT.GLOW = hex("a9c6ff")
-- rims BEHIND the subject as the camera sees it (warm on the camera's right, cold on its left), a soft key by the lens
local function iconLights(f, p, cam, gun, T)
	local up = Vector3.yAxis
	local fwd = Vector3.new(p.X - cam.X, 0, p.Z - cam.Z).Unit
	local rt = fwd:Cross(up)
	XT.lamp(f, p + fwd * 1.8 + rt * 2.4 - up * 1.0, hex("ffb36b"), 7, 6.5)
	XT.lamp(f, p + fwd * 1.8 - rt * 2.4 + up * 1.6, hex("9fc0ff"), 7, 3.5)
	XT.lamp(f, cam + up * 2 - rt * 2, hex("ffe6cc"), 14, 1.1, true)
	if gun then
		local g = gun:GetPivot().Position
		XT.lamp(f, g + (cam - g).Unit * 2.2 + up * 0.6, hex("ffffff"), 6, T and T.gunFill or 2.6)
	end
	return fwd, rt
end
-- the corners of a part, or of every visible part of a model (a model's box counts its invisible helper parts)
local function corners(x, out)
	if not x:IsA("BasePart") then
		for _, p in x:GetDescendants() do if p:IsA("BasePart") and p.Transparency < 0.99 then corners(p, out) end end
		return
	end
	local cf, s = x.CFrame, x.Size
	for _, a in { -1, 1 } do for _, b in { -1, 1 } do for _, c in { -1, 1 } do
		table.insert(out, cf * Vector3.new(a * s.X / 2, b * s.Y / 2, c * s.Z / 2))
	end end end
end
-- aim at the middle of the points as the lens sees them (rolled: + puts the barrel up-left), and the fov that holds them all in the square
local function fit(camPos, pts, margin, roll)
	local look = Vector3.zero
	for _, p in pts do look += p end
	look /= #pts
	local half = 0.3
	for _ = 1, 4 do
		local cf = CFrame.lookAt(camPos, look) * CFrame.Angles(0, 0, math.rad(roll or 0))
		local x0, x1, y0, y1 = math.huge, -math.huge, math.huge, -math.huge
		for _, p in pts do
			local q = cf:PointToObjectSpace(p)
			local d = -q.Z
			if d > 0.2 then
				x0 = math.min(x0, q.X / d); x1 = math.max(x1, q.X / d)
				y0 = math.min(y0, q.Y / d); y1 = math.max(y1, q.Y / d)
			end
		end
		look = cf * Vector3.new((x0 + x1) / 2 * 10, (y0 + y1) / 2 * 10, -10)
		half = math.max(x1 - x0, y1 - y0) / 2
	end
	return CFrame.lookAt(camPos, look) * CFrame.Angles(0, 0, math.rad(roll or 0)), math.deg(2 * math.atan(half * (1 + margin)))
end
-- the sky card: square to the lens, D studs out, a top-to-bottom blue-hour gradient and a soft round glow at glowAt
local function skyCard(f, cf, fov, D, glowAt, T)
	local h = 2 * D * math.tan(math.rad(fov) / 2) * 1.75 -- (room for the roll)
	local w = h * 1.45
	local card = part(f, nil, Vector3.new(w, h, 0.2), CFrame.lookAt(cf.Position + cf.LookVector * D, cf.Position), XT.SKY[2])
	card.CastShadow = false
	if T.washOnly then card.Transparency = 1 end -- (glow rings only: the world behind shows through)
	local g = Instance.new("SurfaceGui")
	g.Face = Enum.NormalId.Front; g.LightInfluence = 0
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 30
	g.Parent = card
	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1); bg.BorderSizePixel = 0; bg.BackgroundColor3 = Color3.new(1, 1, 1); bg.Parent = g
	local gr = Instance.new("UIGradient")
	gr.Rotation = 90
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, XT.SKY[1]), ColorSequenceKeypoint.new(0.55, XT.SKY[2]), ColorSequenceKeypoint.new(1, XT.SKY[3]) })
	gr.Parent = bg
	if T.washOnly then bg.BackgroundTransparency = 1 end
	-- the glow: rings of a faint pale blue stacked smaller and smaller (the middle gets every ring)
	local n = cf.LookVector
	local dir = (glowAt - cf.Position).Unit
	local hit = cf.Position + dir * (D / dir:Dot(n))
	local q = card.CFrame:PointToObjectSpace(hit)
	local gx, gy = 0.5 - q.X / w, 0.5 - q.Y / h
	local R = h * 30 * (T.glowSize or 0.8) * 1.3 / 1.75 -- (the glow keeps its size on the bigger card)
	local N = T.rings or 16
	for i = 1, N do
		local ring = Instance.new("Frame")
		ring.AnchorPoint = Vector2.new(0.5, 0.5); ring.Position = UDim2.fromScale(gx, gy)
		ring.Size = UDim2.fromOffset(R * i / N, R * i / N)
		ring.BackgroundColor3 = T.glowColor or XT.GLOW; ring.BackgroundTransparency = T.glow or 0.92; ring.BorderSizePixel = 0
		local uc = Instance.new("UICorner"); uc.CornerRadius = UDim.new(0.5, 0); uc.Parent = ring
		ring.Parent = g
	end
	return card
end
-- comp 3's close shot (camera from the take's numbers, no fit; see XT.ICONS.C)
local function iconClose(T, take)
	local old = workspace:FindFirstChild(XT.FOLDER)
	if old then old:Destroy() end
	local f = Instance.new("Folder"); f.Name = XT.FOLDER
	local up = Vector3.yAxis
	local pol = T.polish == true
	local P = at(-4.5, 79.5, T.lift or XT.LIFT)
	local y = math.rad(T.yaw or 0)
	local dir = Vector3.new(math.sin(y), 0, -math.cos(y))
	local jacket = hex(if pol and T.jacket then T.jacket else "b3262e")
	local hero = XT.body(f, { name = "Hero", pose = "hero_run", cf = facing(P, P + dir), colors = { hex("c98e64"), jacket, hex("2a2f3a") } })
	local hat = XT.headHat(hero, "santa", -8)
	local gun = XT.arm(hero, "ar", "xcane", nil)
	XT.aimAt(hero, gun, P + dir * 40 + up * 4.5)
	local gp, mzA = gun:FindFirstChild("Grip", true), gun:FindFirstChild("Muzzle", true)
	local d = mzA.WorldPosition - gp.WorldPosition
	dir = Vector3.new(d.X, 0, d.Z).Unit
	local head = hero:FindFirstChild("Head").Position
	local rt = dir:Cross(up)
	local a = math.rad(T.az)
	local camPos = head + (dir * math.cos(a) + rt * math.sin(a)) * T.dist + up * T.h
	local camCF = CFrame.lookAt(camPos, head + up * T.lookUp + dir * T.lookFwd) * CFrame.Angles(0, 0, math.rad(T.camRoll or 0))
	-- round 2's light: two lamps between the lens and him, a key by the lens, a fill on the rifle
	local fwd = Vector3.new(head.X - camPos.X, 0, head.Z - camPos.Z).Unit
	local crt = fwd:Cross(up)
	local k = if pol then T.front or 1 else 1
	XT.lamp(f, head - fwd * 2.5 - crt * 1.6 + up * 1.2, hex("ffb36b"), 8, 3 * k)
	XT.lamp(f, head - fwd * 2.5 + crt * 1.8 + up * 0.6, hex("9fc0ff"), 8, 2.5 * k)
	XT.lamp(f, camPos + up * 1.8 - crt * 1.2, hex("ffe6cc"), 12, 1.4, true)
	local g = gun:GetPivot().Position
	if pol then XT.lamp(f, g + (camPos - g).Unit * 2, hex("ffffff"), 7, T.gunFill or 2.4)
	else XT.lamp(f, g + (camPos - g).Unit * 2, hex("fff4e6"), 5, 1) end
	XT.snow(f, CFrame.new(head + fwd * 9 + up), Vector3.new(16, 12, 16), T.flakes or 140)
	local mz = XT.muzzle(gun)
	if mz then XT.shot(f, mz, mz.Position + (mz.Position - gp.WorldPosition).Unit * ((T.tracer or 3) + 2.1), gun) end
	if T.gunHat then
		local GH = mod("GunHats")
		pcall(GH.attach, gun, "ar", T.gunHat, HAND_K, true, GH.THIRD)
		for _, x in gun:GetDescendants() do if x:IsA("BasePart") then quiet(x) end end
	end
	if pol then
		-- rims BEHIND the rifle and the hat as the lens sees them (cold on the rifle, warm on the hat)
		local pts = {}
		corners(gun, pts)
		local gc = Vector3.zero
		for _, p in pts do gc += p end
		gc /= math.max(#pts, 1)
		XT.lamp(f, gc + (gc - camPos).Unit * 1.6 + up * 1.4, hex("cfe0ff"), 7, T.rimGun or 5)
		local hp = if hat then hat:GetPivot().Position else head
		XT.lamp(f, hp + (hp - camPos).Unit * 1.4 + up * (T.rimHatUp or 0.8), hex("ffb36b"), 5, T.rimHat or 4.5)
		-- polish round 2 (critics on P3): the lower rifle's partner stripes lit, a warm edge on the jacket, the gun hat
		-- its own rim, the bobble calmer
		if T.lowFill then
			for _, n in { "mag_wzB__dark", "grip_wzB__dark" } do
				local p = gun:FindFirstChild(n, true)
				if p and p:IsA("BasePart") then XT.lamp(f, p.Position + (camPos - p.Position).Unit * 1.6, hex("ffffff"), 3.5, T.lowFill) end
			end
		end
		if T.rimJacket then
			for _, n in { "LeftUpperArm", "RightUpperArm", "UpperTorso" } do
				local p = hero:FindFirstChild(n)
				if p then XT.lamp(f, p.Position + (p.Position - camPos).Unit * 1.3 + up * 1.1, hex("ffb36b"), 3.2, T.rimJacket) end
			end
		end
		local gh = gun:FindFirstChild("GunHat", true)
		if gh and T.rimGunHat then
			local q = gh:GetPivot().Position
			XT.lamp(f, q + (q - camPos).Unit * 1.0 + up * 0.7, hex("cfe0ff"), 3, T.rimGunHat)
		end
		if T.bobble then
			for _, m in { hat, gh } do
				for _, x in (if m then m:GetDescendants() else {}) do
					if x:IsA("BasePart") and x.Material == Enum.Material.Neon then x.Material = Enum.Material.SmoothPlastic end
				end
			end
		end
		local W = T.wash
		if W then
			skyCard(f, camCF, T.fov, (head - camPos).Magnitude + (W.back or 14), gc,
				{ washOnly = true, glow = W.glow, rings = W.rings, glowSize = W.glowSize, glowColor = hex(W.color) })
		end
	end
	f.Parent = workspace
	for _, x in f:GetDescendants() do if x:IsA("Constraint") then x.Visible = false end end
	local note = XT.look(true)
	local cam = workspace.CurrentCamera
	cam.FieldOfView = T.fov
	cam.CFrame = camCF
	f:SetAttribute("CamCF", cam.CFrame)
	return note .. " | icon " .. (take or "C") .. (if pol then " polished" else " raw") .. " cam " .. tostring(camPos - XT.O)
end
function XT.icon(take, over)
	local T = table.clone(XT.ICONS[take or "D"])
	for k, v in (over or {}) do T[k] = v end
	if T.kind == "close" then return iconClose(T, take) end
	local old = workspace:FindFirstChild(XT.FOLDER)
	if old then old:Destroy() end
	local f = Instance.new("Folder"); f.Name = XT.FOLDER
	local up = Vector3.yAxis
	local P = at(-4.5, 79.5, T.lift or XT.LIFT)
	local y = math.rad(T.yaw or 0)
	local dir = Vector3.new(math.sin(y), 0, -math.cos(y))
	local hero = XT.body(f, { name = "Hero", pose = "hero_run", cf = facing(P, P + dir), colors = { hex("c98e64"), hex("b3262e"), hex("2a2f3a") } })
	local hat = XT.headHat(hero, "santa", -8)
	local gun = XT.arm(hero, "ar", "xcane", nil)
	local gp = gun:FindFirstChild("Grip", true)
	if T.gunK then -- (a uniform scale of the whole rifle, kept in the hand: the barrel reads at 64 px)
		local g0 = gp.WorldPosition
		gun:ScaleTo(gun:GetScale() * T.gunK)
		gun:PivotTo(gun:GetPivot() + (g0 - gp.WorldPosition))
	end
	XT.aimAt(hero, gun, P + dir * 40 + up * 4.5)
	local mzA = gun:FindFirstChild("Muzzle", true)
	local d = mzA.WorldPosition - gp.WorldPosition
	dir = Vector3.new(d.X, 0, d.Z).Unit
	local head = hero:FindFirstChild("Head").Position
	local rt = dir:Cross(up)
	local a = math.rad(T.az)
	local camPos = head + (dir * math.cos(a) + rt * math.sin(a)) * T.dist + up * T.h
	-- the shot first: its flash is one of the points the frame must hold
	local mz = XT.muzzle(gun)
	local tip, bd = XT.shot(f, mz, mz.Position + (mzA.WorldPosition - gp.WorldPosition).Unit * (T.tracer + 2.1), gun)
	local star = CFrame.lookAt(tip + bd * 0.35, camPos)
	local k = T.star or 1
	local o = part(f, Enum.PartType.Ball, Vector3.one * 1.5 * k, star, hex("ffc65a"), Enum.Material.Neon); o.Transparency = 0.4; o.CastShadow = false
	for i = 0, 5 do
		local len = (if i % 2 == 0 then 1.5 else 0.9) * k
		part(f, nil, Vector3.new(0.22 * math.max(k, 0.6), len, 0.05), star * CFrame.Angles(0, 0, math.rad(60 * i + 10)) * CFrame.new(0, len / 2 + 0.35 * k, 0), hex("fff2b0"), Enum.Material.Neon).CastShadow = false
	end
	local pts = {}
	if hat then corners(hat, pts) end
	for _, n in { "Head", "UpperTorso", "LeftUpperArm", "LeftLowerArm", "RightUpperArm", "RightLowerArm" } do
		local p = hero:FindFirstChild(n)
		if p then corners(p, pts) end
	end
	corners(gun, pts)
	local cr = Vector3.new(head.X - camPos.X, 0, head.Z - camPos.Z).Unit:Cross(up)
	local torso = hero:FindFirstChild("UpperTorso")
	if T.padR and torso then table.insert(pts, torso.Position + cr * (torso.Size.X / 2 + T.padR)); table.insert(pts, head + cr * T.padR) end
	for _, v in { Vector3.xAxis, -Vector3.xAxis, Vector3.yAxis, -Vector3.yAxis } do table.insert(pts, star * (v * 1.9 * k)) end -- (the star's spike tips)
	local camCF, fov = fit(camPos, pts, T.margin, T.roll)
	-- every joint and weld drawn in Studio (the thin white lines over round 2) off
	for _, x in f:GetDescendants() do if x:IsA("Constraint") then x.Visible = false end end
	local fwd, crt = iconLights(f, head, camPos, gun, T)
	local D = (head - camPos).Magnitude + (T.back or 26)
	skyCard(f, camCF, fov, D, (hat and hat:GetPivot().Position) or head, T)
	XT.snow(f, CFrame.new(head + fwd * 8 + up * 0.5), Vector3.new(16, 12, 16), T.flakes or 90)
	if T.outline then
		local hl = Instance.new("Highlight")
		hl.FillTransparency = 1; hl.OutlineColor = Color3.new(1, 1, 1); hl.OutlineTransparency = T.outline == true and 0.1 or T.outline
		hl.DepthMode = Enum.HighlightDepthMode.Occluded; hl.Adornee = hero; hl.Parent = hero
	end
	f.Parent = workspace
	for _, x in f:GetDescendants() do if x:IsA("Constraint") then x.Visible = false end end
	local note = XT.look(true)
	local cam = workspace.CurrentCamera
	cam.FieldOfView = fov
	cam.CFrame = camCF
	f:SetAttribute("CamCF", cam.CFrame)
	return note .. " | icon " .. (take or "D") .. " fov " .. string.format("%.1f", fov) .. " cam " .. tostring(camPos - XT.O)
end

return XT
