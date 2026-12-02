local strings = Ext.Require("Translations.lua")

local function apply(object, fields)
    if not object then return end
    for field, value in pairs(fields) do
        local english, handle = value[1], value[2]
        if object[field] == english then
            local text = Ext.GetTranslatedString(handle, english)
            if text ~= english then
                object[field] = text
            end
        end
    end
end

local function patchSkills()
    for skill, fields in pairs(strings.skills) do
        apply(Ext.GetStat(skill), fields)
    end
end

local function applyTooltip(element, field, lookup)
    local value = element[field]
    local handle = lookup[value]
    if handle then
        element[field] = Ext.GetTranslatedString(handle, value)
    end
end

-- Derpy installs its own text callbacks before the dependent add-on loads.
Ext.RegisterListener("StatsLoaded", patchSkills)

local tooltipsRegistered = false
Ext.RegisterListener("SessionLoaded", function()
    if Ext.GetTranslatedString("h67b98a09gd45eg4f51ga676gba51abe7a294", "") == "" then return end
    patchSkills()

    local epip = Mods.EpipEncounters
    if not epip then return end
    local statsTab = epip.Epip.GetFeature("Feature_CustomStats")
    if statsTab then
        for node, fields in pairs(strings.ascensions) do
            apply(statsTab.STATS[node], fields)
        end
    end

    if tooltipsRegistered then return end
    local tooltip = epip.Game.Tooltip
    tooltip.RegisterListener("Talent", nil, function(_, _, data)
        for _, element in ipairs(data:GetElements("TalentDescription")) do
            applyTooltip(element, "Description", strings.tooltips.Talent)
        end
    end)
    tooltip.RegisterListener("Item", nil, function(_, data)
        for _, element in ipairs(data:GetElements("ConsumableEffect")) do
            applyTooltip(element, "Label", strings.tooltips.Item)
        end
    end)
    tooltip.RegisterListener("Skill", nil, function(_, _, data)
        for _, element in ipairs(data:GetElements("SkillProperties")) do
            for _, property in ipairs(element.Properties) do
                applyTooltip(property, "Label", strings.tooltips.Skill)
            end
        end
    end)
    tooltipsRegistered = true
end)
