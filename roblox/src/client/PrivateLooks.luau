-- Session state is entirely local. Ordinary skin choices still use the normal server path.
local me = game:GetService("Players").LocalPlayer
local changed = Instance.new("BindableEvent")
local trial = {changed = changed.Event}
local selected = {}
local catalog = {}
function trial.model(id)
 return id and catalog[id] or nil
end
function trial.option(wid)
 for id,m in catalog do
  if m:GetAttribute("Weapon")==wid then return id end
 end
end
function trial.current(wid)
 local id = selected[wid]
 if id and catalog[id] then return id end
 return nil
end
function trial.choose(wid,id)
 if id ~= nil and (not catalog[id] or catalog[id]:GetAttribute("Weapon") ~= wid) then return false end
 if selected[wid] ~= id then
  selected[wid] = id
  changed:Fire(wid)
 end
 return true
end
if game.CreatorType == Enum.CreatorType.User and me.UserId == game.CreatorId then
 task.spawn(function()
  local gui = me:WaitForChild("PlayerGui")
  local function attach(folder)
   if folder.Name ~= "PrivateLooks" then return end
   local function register(m)
    if not m:IsA("Model") then return end
    local count = m:GetAttribute("PartCount")
    if not count or #m:GetChildren() < count or catalog[m.Name] == m then return end
    catalog[m.Name] = m
    changed:Fire(m:GetAttribute("Weapon"))
   end
   folder.DescendantAdded:Connect(function(o)
    local m = if o:IsA("Model") then o else o.Parent
    if m then task.defer(register,m) end
   end)
   for _,m in folder:GetChildren() do register(m) end
  end
  gui.ChildAdded:Connect(attach)
  local existing = gui:FindFirstChild("PrivateLooks")
  if existing then attach(existing) end
 end)
end
return trial