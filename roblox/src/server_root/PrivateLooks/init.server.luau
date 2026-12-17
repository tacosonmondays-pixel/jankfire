-- Owner-only cosmetic trial. No catalog entries, inventory grants or client requests.
local Players = game:GetService("Players")
local storage = game:GetService("ServerStorage")
local bases = game:GetService("ReplicatedStorage"):WaitForChild("JankfireWeapons")
local function deliver(player)
 if game.CreatorType ~= Enum.CreatorType.User or player.UserId ~= game.CreatorId or player.UserId ~= 2833796200 then return end
 local gui = player:WaitForChild("PlayerGui",30)
 local source = storage:FindFirstChild("Encore_Skin_Preview")
 if not gui or not source or gui:FindFirstChild("PrivateLooks") then return end
 local folder = Instance.new("ScreenGui")
 folder.Name = "PrivateLooks"
 folder.ResetOnSpawn = false
 folder.Enabled = false
 for _,src in source:GetChildren() do
  local key = src:GetAttribute("SkinKey")
  local wid = src:GetAttribute("Weapon")
  local base = wid and bases:FindFirstChild("w_"..wid)
  if not (key and base and src:IsA("Model")) then continue end
  local m = Instance.new("Model")
  m.Name = key
  m:SetAttribute("Weapon",wid)
  m:SetAttribute("Title",(src.Name:gsub("-"," ")))
  m:SetAttribute("Set","kit")
  m:SetAttribute("Paint","kit")
  m.WorldPivot = CFrame.identity
  -- Expand the fitting bounds by the relief while retaining the same base transform.
  local bc,bs = base:GetBoundingBox()
  local lo,hi = base:GetAttribute("FileLo"),base:GetAttribute("FileHi")
  local scale = (hi-lo)/bs
  local offset = (lo+hi)/2
  local count = 0
  for _,p in src:GetDescendants() do
   if not p:IsA("MeshPart") then continue end
   local q = p:Clone()
   local rel = bc:ToObjectSpace(p.CFrame)
   q.CFrame = CFrame.new(rel.Position*scale+offset)*rel.Rotation
   q.Size = p.Size*scale
   q:SetAttribute("NoWrap",true)
   if not p.Name:find("_wz",1,true) then q:SetAttribute("TrialRelief",true) end
   q.Parent = m
   count += 1
  end
  if count == 0 then m:Destroy() continue end
  local cf,size = m:GetBoundingBox()
  m:SetAttribute("FileLo",cf.Position-size/2)
  m:SetAttribute("FileHi",cf.Position+size/2)
  m:SetAttribute("PartCount",count)
  m.Parent = folder
 end
 local light = script:FindFirstChild("AuroraLight")
 if light and folder:FindFirstChild("sniper_auroracrystal") then light:Clone().Parent = folder end
 if player.Parent == Players and not gui:FindFirstChild(folder.Name) then folder.Parent = gui else folder:Destroy() end
end
Players.PlayerAdded:Connect(deliver)
for _,p in Players:GetPlayers() do task.spawn(deliver,p) end