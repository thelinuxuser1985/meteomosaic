import QtQuick
import org.kde.plasma.configuration
import "../ui/Strings.js" as S

// Pages of the settings dialog; their titles follow the system language.
ConfigModel {
    id: model
    readonly property string lang: S.siteLang(Qt.locale().name)
    ConfigCategory {
        name: S.tr(model.lang, "c_p_place")
        icon: "mark-location"
        source: "configCity.qml"
    }
    ConfigCategory {
        name: S.tr(model.lang, "c_p_look")
        icon: "preferences-desktop-theme"
        source: "configLook.qml"
    }
    ConfigCategory {
        name: S.tr(model.lang, "c_p_alv")
        icon: "dialog-warning"
        source: "configAlerts.qml"
    }
    ConfigCategory {
        name: S.tr(model.lang, "c_p_upd")
        icon: "system-software-update"
        source: "configUpdates.qml"
    }
}
