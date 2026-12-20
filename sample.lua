-- Sample Roblox / Lua script để test obfuscator
local args = {...}
local function compute(a, b)
    local sum = 0
    for i = 1, a do
        sum = sum + (i * b)
    end
    return sum
end

print("[Test] Ket qua tinh toan:", compute(5, 3))
if args[1] then
    print("[Test] Tham so truyen vao:", args[1])
end
return "OK_LURAPH_V15_2"
