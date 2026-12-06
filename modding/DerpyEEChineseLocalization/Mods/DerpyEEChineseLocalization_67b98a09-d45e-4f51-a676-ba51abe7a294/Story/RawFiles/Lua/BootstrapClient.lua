local strings = Ext.Require("Translations.lua")
local LANG_HANDLE = "h67b98a09gd45eg4f51ga676gba51abe7a294"

local function getTranslated(handle, fallback)
    if not handle or handle == "" then return fallback or "" end
    local ok, text = pcall(function()
        if Ext.L10N and Ext.L10N.GetTranslatedString then
            return Ext.L10N.GetTranslatedString(handle, fallback or "")
        end
        return Ext.GetTranslatedString(handle, fallback or "")
    end)
    if ok and type(text) == "string" then
        return text
    end
    return fallback or ""
end

local function isChineseActive()
    return getTranslated(LANG_HANDLE, "") ~= ""
end

local function hasChinese(text)
    return type(text) == "string" and string.find(text, "[\228-\233][\128-\191][\128-\191]") ~= nil
end

local function registerKeyedL10N()
    if not isChineseActive() or not strings.keys then return false end
    if not (Ext and Ext.L10N) then return false end
    for key, info in pairs(strings.keys) do
        local handle, srcHandle = info[1], info[2]
        local text = getTranslated(handle, "")
        if text ~= "" then
            if Ext.L10N.CreateTranslatedStringHandle then
                pcall(Ext.L10N.CreateTranslatedStringHandle, handle, text)
            end
            if Ext.L10N.CreateTranslatedStringKey then
                pcall(Ext.L10N.CreateTranslatedStringKey, key, handle)
            end
            if Ext.L10N.CreateTranslatedString then
                pcall(Ext.L10N.CreateTranslatedString, handle, text)
                pcall(Ext.L10N.CreateTranslatedString, key, text)
            end
            if srcHandle and srcHandle ~= "" and srcHandle ~= handle then
                if Ext.L10N.CreateTranslatedStringHandle then
                    pcall(Ext.L10N.CreateTranslatedStringHandle, srcHandle, text)
                end
                if Ext.L10N.CreateTranslatedString then
                    pcall(Ext.L10N.CreateTranslatedString, srcHandle, text)
                end
            end
        end
    end
    return true
end

local function syncStatuses()
    if not registerKeyedL10N() or not strings.statuses then return end
    local getStat = (Ext.Stats and Ext.Stats.Get) or Ext.GetStat
    local syncStat = Ext.Stats and Ext.Stats.Sync
    if not getStat then return end
    for statusId, info in pairs(strings.statuses) do
        local nameKey, _, descKey = info[1], info[2], info[3]
        local ok, stat = pcall(getStat, statusId)
        if ok and stat then
            if nameKey and nameKey ~= "" and (not stat.DisplayName or stat.DisplayName == "") then
                pcall(function() stat.DisplayName = nameKey end)
            end
            if descKey and descKey ~= "" and (not stat.Description or stat.Description == "") then
                pcall(function() stat.Description = descKey end)
            end
            if syncStat then
                pcall(syncStat, statusId, false)
            end
        end
    end
end

local function apply(object, fields)
    if not object then return end
    for field, value in pairs(fields) do
        local english, handle = value[1], value[2]
        if object[field] == english then
            local text = getTranslated(handle, english)
            if text ~= english and text ~= "" then
                object[field] = text
            end
        end
    end
end

local function patchSkills()
    syncStatuses()
    if not isChineseActive() then return end
    for skill, fields in pairs(strings.skills) do
        apply(Ext.GetStat(skill), fields)
    end
end

local function applyTooltip(element, field, lookup)
    local value = element[field]
    local handle = lookup[value]
    if handle then
        element[field] = getTranslated(handle, value)
    end
end

local function patchStatusTooltip(_, status, data)
    if not status or not data or not strings.statuses then return end
    local sid = nil
    pcall(function() sid = status.StatusId end)
    local info = sid and strings.statuses[sid]
    if not info then return end
    local nameHandle, descHandle = info[2], info[4]
    if nameHandle and nameHandle ~= "" then
        local nameEl = data.GetElement and data:GetElement("StatusName")
        if nameEl and not hasChinese(nameEl.Label) then
            local cnName = getTranslated(nameHandle, "")
            if cnName ~= "" then
                nameEl.Label = cnName
            end
        end
    end
    if descHandle and descHandle ~= "" then
        local descEl = data.GetElement and data:GetElement("StatusDescription")
        if descEl and not hasChinese(descEl.Label) then
            local cnDesc = getTranslated(descHandle, "")
            if cnDesc ~= "" and not string.find(cnDesc, "%[%d+%%?%]") then
                descEl.Label = cnDesc
            end
        end
    end
end

-- Derpy installs its own text callbacks before the dependent add-on loads.
Ext.RegisterListener("StatsLoaded", patchSkills)

local tooltipsRegistered = false
Ext.RegisterListener("SessionLoaded", function()
    if not isChineseActive() then return end
    patchSkills()

    local epip = Mods and Mods.EpipEncounters
    if epip and epip.Epip and epip.Epip.GetFeature then
        local statsTab = epip.Epip.GetFeature("Feature_CustomStats")
        if statsTab and statsTab.STATS then
            for node, fields in pairs(strings.ascensions) do
                apply(statsTab.STATS[node], fields)
            end
        end
    end

    if tooltipsRegistered then return end
    local tooltip = (epip and epip.Game and epip.Game.Tooltip) or (Game and Game.Tooltip)
    if tooltip and tooltip.RegisterListener then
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
        tooltip.RegisterListener("Status", nil, patchStatusTooltip)
        tooltipsRegistered = true
    end
end)
