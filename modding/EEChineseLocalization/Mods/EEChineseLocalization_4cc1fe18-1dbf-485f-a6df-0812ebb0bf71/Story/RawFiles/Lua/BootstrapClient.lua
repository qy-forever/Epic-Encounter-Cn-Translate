local strings = Ext.Require("Translations.lua")
local okEpipReq, epipStrings = pcall(Ext.Require, "EpipTranslations.lua")
if not okEpipReq or type(epipStrings) ~= "table" then
    epipStrings = {}
end

local LANG_HANDLE = "h4cc1fe18g1dbfg485fga6dfg0812ebb0bf71"
local EPIP_SC_JSON = "Mods/EpipEncounters_7d32cb52-1cfd-4526-9b84-db4867bf9356/Localization/Epip/Simplified Chinese/EpipEncounters.json"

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

local function hasChinese(text)
    return type(text) == "string" and string.find(text, "[\228-\233][\128-\191][\128-\191]") ~= nil
end

local function registerKeyedL10N()
    if not strings.keys or not (Ext and Ext.L10N) then return false end
    local registered = false
    for key, info in pairs(strings.keys) do
        local handle, srcHandle = info[1], info[2]
        local text = getTranslated(handle, "")
        if text ~= "" then
            registered = true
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
    return registered
end

local function applyUIHandles()
    if not epipStrings.ui_handles or not (Ext and Ext.L10N) then return end
    for handle, fallbackText in pairs(epipStrings.ui_handles) do
        local text = getTranslated(handle, "")
        if text ~= "" then
            if Ext.L10N.CreateTranslatedStringHandle then
                pcall(Ext.L10N.CreateTranslatedStringHandle, handle, text)
            end
            if Ext.L10N.CreateTranslatedString then
                pcall(Ext.L10N.CreateTranslatedString, handle, text)
            end
        end
    end
end

local function syncStatuses()
    applyUIHandles()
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

local function applyEpipTranslations()
    if getTranslated(LANG_HANDLE, "") == "" then return end
    if not epipStrings.epip_json then return end

    local epip = Mods and Mods.EpipEncounters
    local textLib = epip and epip.Text
    local curLang = nil
    if textLib and textLib.GetCurrentLanguage then
        local okLang, lang = pcall(textLib.GetCurrentLanguage)
        if okLang and type(lang) == "string" and lang ~= "" then
            curLang = lang
        end
    end
    if curLang and curLang ~= "Chinese" and curLang ~= "Simplified Chinese" then
        return
    end
    local targetLang = curLang or "Chinese"

    if textLib and targetLang == "Chinese" and textLib.LoadLocalization then
        pcall(textLib.LoadLocalization, "Chinese", EPIP_SC_JSON)
    end

    for handle, cnText in pairs(epipStrings.epip_json) do
        if type(cnText) == "string" and cnText ~= "" then
            if textLib and textLib.SetTranslatedStringTranslation then
                pcall(textLib.SetTranslatedStringTranslation, handle, targetLang, cnText)
            end
            if Ext and Ext.L10N then
                if Ext.L10N.CreateTranslatedStringHandle then
                    pcall(Ext.L10N.CreateTranslatedStringHandle, handle, cnText)
                end
                if Ext.L10N.CreateTranslatedString then
                    pcall(Ext.L10N.CreateTranslatedString, handle, cnText)
                end
            end
        end
    end

    if epipStrings.epip_string_keys and Ext and Ext.L10N then
        for key, handle in pairs(epipStrings.epip_string_keys) do
            local cnText = epipStrings.epip_json[handle]
            if cnText and cnText ~= "" then
                if Ext.L10N.CreateTranslatedStringKey then
                    pcall(Ext.L10N.CreateTranslatedStringKey, key, handle)
                end
                if Ext.L10N.CreateTranslatedString then
                    pcall(Ext.L10N.CreateTranslatedString, key, cnText)
                end
            end
        end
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

Ext.RegisterListener("StatsLoaded", syncStatuses)

local tooltipRegistered = false
Ext.RegisterListener("SessionLoaded", function()
    if getTranslated(LANG_HANDLE, "") == "" then return end
    syncStatuses()
    applyEpipTranslations()
    if tooltipRegistered then return end
    local epip = Mods and Mods.EpipEncounters
    local tooltip = (epip and epip.Game and epip.Game.Tooltip) or (Game and Game.Tooltip)
    if tooltip and tooltip.RegisterListener then
        tooltip.RegisterListener("Status", nil, patchStatusTooltip)
        tooltipRegistered = true
    end
end)
