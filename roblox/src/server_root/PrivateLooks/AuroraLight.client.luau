-- JANKFIRE | Aurora Crystal. This script is delivered to the owner with PrivateLooks.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local owner = Players.LocalPlayer
if owner.UserId ~= game.CreatorId or owner.UserId ~= 2833796200 then return end
local gui = owner:WaitForChild("PlayerGui")
local key = "sniper_auroracrystal"
local active = {}
local watchedCamera
local cameraHook
local pi, sin, cos = math.pi, math.sin, math.cos
local ice = Color3.fromRGB(255,235,255)
local lilac = Color3.fromRGB(216,148,255)
local violet = Color3.fromRGB(148,85,255)

-- All decorative parts are local, reused, outside the preview model's fit bounds.
local function part(folder, name, color, shape)
 local obj = Instance.new("Part")
 obj.Name = name
 obj.Shape = shape or Enum.PartType.Block
 obj.Anchored = true
 obj.CastShadow = false
 obj.CanQuery = false
 obj.CanCollide = false
 obj.CanTouch = false
 obj.Material = Enum.Material.Neon
 obj.Color = color
 obj.Transparency = 1
 obj.Size = Vector3.one * .01
 obj.Parent = folder
 return obj
end
local function show(o, alpha)
 local tr = 1 - math.clamp(alpha,0,1)
 if math.abs(o.Transparency - tr) > .009 or tr == 1 and o.Transparency < 1 then o.Transparency = tr end
end
local function visible(vp)
 local o = vp
 while o and o ~= gui do
  if o:IsA("GuiObject") and not o.Visible then return false end
  if o:IsA("ScreenGui") and not o.Enabled then return false end
  o = o.Parent
 end
 return o == gui
end
local function drop(m)
 local a = active[m]
 if not a then return end
 active[m] = nil
 if a.sky then a.sky:Destroy() end
 a.folder:Destroy()
 if a.anchors then for _,att in a.anchors do att:Destroy() end end
 if a.light and a.light.Parent then a.light.Brightness=a.brightness end
 if a.gem.Parent then a.gem.Color = a.orig end
 if a.band.Parent then a.band.Color = a.origBand end
end
local function thread(a, j)
 local pieces={}
 local last
 for i=0,5 do
  local at=Instance.new("Attachment")
  at.Name="AuroraArc"
  at.Parent=a.root
  table.insert(a.anchors,at)
  if last then
   local b=Instance.new("Beam")
   b.Name="Ice silk"
   b.Enabled=false
   b.Attachment0=last
   b.Attachment1=at
   b.FaceCamera=true
   b.LightInfluence=0
   b.LightEmission=.64
   b.Segments=8
   b.Color=ColorSequence.new(j==1 and lilac or violet,j==1 and ice or lilac)
   b.Parent=a.folder
   pieces[i]=b
  end
  last=at
 end
 return pieces
end
local function build(a)
 local fp = not a.vp
 a.curves = {}
 a.flakes = {}
 a.dust = {}
 local f = a.folder
 for j=1,2 do
  if fp then
   a.anchors=a.anchors or {}
   a.curves[j]=thread(a,j)
   continue
  end
  local points = {}
  for i=1,30 do
   points[i]=part(f,"Polar strand",j==1 and lilac or violet)
  end
  a.curves[j]=points
 end
 for j=1,(fp and 5 or 6) do
  local flake = {}
  for k=1,3 do
   flake[k]=part(f,"Ice star",ice)
  end
  flake[4]=part(f,"Ice centre",lilac)
  a.flakes[j]=flake
 end
 for j=1,(fp and 10 or 14) do
  a.dust[j]=part(f,"Ice mote",j%2==0 and lilac or ice,Enum.PartType.Ball)
 end
end
local function register(m)
 if active[m] or not m.Parent or m:GetAttribute("Skin")~=key then return end
 local vp = m:FindFirstAncestorWhichIsA("ViewportFrame")
 if not vp and m.Parent ~= workspace.CurrentCamera then return end
 local root=m.PrimaryPart
 local gem=m:FindFirstChild("Aurora Crystal6")
 local band=m:FindFirstChild("Aurora Crystal7")
 if not (root and gem and band) then return end
 local folder=Instance.new("Folder")
 folder.Name="AuroraLight"
 local a={root=root,gem=gem,band=band,orig=gem.Color,origBand=band.Color,folder=folder,vp=vp}
 if not vp then
  -- The viewmodel already has its own strong light. Keep deep violet in the shadows.
  local light=m:FindFirstChild("Fill",true)
  if light and light:IsA("Light") then
   a.light=light
   a.brightness=light.Brightness
   light.Brightness=a.brightness*.42
  end
 end
 active[m]=a
end
local function watch(o)
 if o:IsA("Model") and o:GetAttribute("Skin")==key then task.defer(register,o) end
end
local function cameraChanged()
 if cameraHook then cameraHook:Disconnect() end
 watchedCamera=workspace.CurrentCamera
 if watchedCamera then
  cameraHook=watchedCamera.ChildAdded:Connect(watch)
  for _,o in watchedCamera:GetChildren() do watch(o) end
 end
end
gui.DescendantAdded:Connect(watch)
for _,o in gui:GetDescendants() do watch(o) end
cameraChanged()
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(cameraChanged)
local function clearCentre(cam,pt)
 local xy,on=cam:WorldToViewportPoint(pt)
 if not on or xy.Z<.18 then return 0 end
 local sz=cam.ViewportSize
 local dist=(Vector2.new(xy.X,xy.Y)-sz*.5).Magnitude / math.max(1,sz.Y)
 return math.clamp((dist-.11)*14,0,1)
end
local function animateSilk(curve,cam,cf,scale,j,t,fade)
 local last
 for i=0,5 do
  local u=i/5
  local phi=u*5.7+t*.94+j*pi
  local r=.078+.138*sin(u*pi)
  local dr=.138*pi*cos(u*pi)
  local pt=Vector3.new(cos(phi)*r,.027+sin(phi)*r,.02-1.43*u)*scale
  local tangent=Vector3.new(dr*cos(phi)-5.7*r*sin(phi),dr*sin(phi)+5.7*r*cos(phi),-1.43)*scale
  local at=if i==0 then curve[1].Attachment0 else curve[i].Attachment1
  at.Position=pt
  at.Axis=tangent.Unit
  local w=scale*(.003+.009*sin(pi*u))
  if i<5 then
   curve[i+1].CurveSize0=tangent.Magnitude/15
   curve[i+1].Width0=w
  end
  if i>0 then
   local b=curve[i]
   b.CurveSize1=tangent.Magnitude/15
   b.Width1=w
   local mid=cf:PointToWorldSpace((pt+last)*.5)
   local alpha=clearCentre(cam,mid)*fade*(.47+.12*cos(9*u-t*2+j))
   b.Enabled=alpha>.01
   if b.Enabled then
    b.Transparency=NumberSequence.new({
     NumberSequenceKeypoint.new(0,1-alpha*sin(pi*(i-1)/5)),
     NumberSequenceKeypoint.new(1,1-alpha*sin(pi*i/5))})
   end
  end
  last=pt
 end
end
local function paint(m,a,t)
 local vp=a.vp
 local fp=not vp
 local cam=if vp then vp.CurrentCamera else watchedCamera
 if not cam or (vp and (vp.AbsoluteSize.X<205 or not visible(vp))) then
  if a.folder.Parent then a.folder.Parent=nil end
  return
 end
 if vp and not vp:FindFirstChildOfClass("Sky") then
  local sky=Lighting:FindFirstChildOfClass("Sky")
  a.sky=if sky and sky.Archivable then sky:Clone() else Instance.new("Sky")
  a.sky.Parent=vp
 end
 local fade=math.clamp(1-a.gem.LocalTransparencyModifier*1.65,0,1)
 if a.gem.Transparency>.95 or fade<.01 then
  if a.folder.Parent then a.folder.Parent=nil end
  return
 end
 if not a.curves then build(a) end
 if not a.folder.Parent then a.folder.Parent=vp or cam end
 local scale=(m:GetAttribute("K") or 1)*m:GetScale()
 local cf=a.root.CFrame
 local flash=math.max(0,cos(t*1.65))^10
 a.gem.Color=a.orig:Lerp(ice,.15+.48*flash)
 a.band.Color=a.origBand:Lerp(ice,.12+.75*math.max(0,cos(t*1.65-.43))^10)
 for j,curve in a.curves do
  if fp then animateSilk(curve,cam,cf,scale,j,t,fade) continue end
  local prev
  for i=0,#curve do
   local u=i/#curve
   local phi=u*5.7+t*.94+j*pi
   local r=(.082+.188*sin(u*pi))
   local z=.52-1.93*u
   local pt=cf:PointToWorldSpace(Vector3.new(cos(phi)*r,.027+sin(phi)*r,z)*scale)
   if prev then
    local obj=curve[i]
    local mid=(pt+prev)*.5
    local amp=sin((i-.5)/#curve*pi)
    local alpha=fade*amp*(.44+.23*cos(9*u-t*2+j))
    if alpha>.01 then
     local w=scale*(.003+.0045*amp)
     obj.Size=Vector3.new(w,w*1.45,(prev-pt).Magnitude+.001)
     obj.CFrame=CFrame.lookAt(mid,pt,cf.UpVector)
    end
    show(obj,alpha)
   end
   prev=pt
  end
 end
 local rot=cam.CFrame.Rotation
 for group,arr in {a.flakes,a.dust} do
  local star=group==1
  for j,ob in arr do
   local phase=(t*(.23+.029*(j%4))+j*.618+group*.19)%1
   local u=(j*.382+group*.27)%1
   local angle=j*2.4+t*.56+group
   local x=(.12+.105*sin(angle))*(j%2==0 and -1 or 1)
   local y=.04+(.5-phase)*(fp and .43 or .82)+.09*cos(angle)
   local z=(fp and -.12 or .48)-u*(fp and 1.19 or 1.89)
   local pos=cf:PointToWorldSpace(Vector3.new(x,y,z)*scale)
   local alpha=fade*sin(pi*phase)^1.3
   if fp then alpha*=clearCentre(cam,pos)*.8 end
   local size=(.037+.019*sin(j*11)^2)*scale*(fp and .75 or 1)
   if star then
    local pose=CFrame.new(pos)*rot*CFrame.Angles(0,0,t*.56+j)
    for k=1,3 do
     local ray=ob[k]
     ray.Size=Vector3.new(size*.095,size,size*.09)
     ray.CFrame=pose*CFrame.Angles(0,0,pi*k/3)
     show(ray,alpha)
    end
    ob[4].Size=Vector3.one*(size*.28)
    ob[4].CFrame=pose*CFrame.Angles(0,0,.78)
    show(ob[4],alpha)
   else
    ob.Size=Vector3.one*(size*.24)
    ob.CFrame=CFrame.new(pos)
    show(ob,alpha*.94)
   end
  end
 end
end
RunService.PreRender:Connect(function()
 local t=os.clock()
 for m,a in active do
  if not m.Parent or not a.root.Parent or not a.gem.Parent or not a.band.Parent
     or (a.vp and (not m:IsDescendantOf(a.vp) or not m:IsDescendantOf(gui))) or (not a.vp and m.Parent~=watchedCamera) then
   drop(m)
  else paint(m,a,t) end
 end
end)
script.Destroying:Connect(function()
 for m in active do drop(m) end
end)