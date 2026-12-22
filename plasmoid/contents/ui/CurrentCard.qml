import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import "Strings.js" as S

// Погода сейчас: слева значок, температура и небо, справа — ветер, влажность, давление и осадки (2 × 2).
Rectangle {
    id: card
    property var cur: ({})        // data.json → current
    property var units: ({ temp: "c", wind: "ms", press: "mmhg" })
    property string lang
    property string skyText
    property string skyIcon
    property string fogTip
    property string age           // «8 мин назад»
    property bool openMeteo: false
    property var hour: null       // ближайший час ленты: сила и вероятность осадков
    property string nationalToday // «meteo.md: слабый дождь»
    property string sourceUrl
    property var tr: k => k

    readonly property bool hasDeg: typeof cur.wind_deg === "number"
    readonly property bool calm: S.isCalm(cur.wind, cur.wind_dir, cur.wind_deg)
    readonly property bool hasHum: typeof cur.humidity === "number"
    readonly property var dew: S.dewPoint(cur.temp, cur.humidity)
    function line(key, value) {
        var k = tr(key)
        return k.charAt(0).toUpperCase() + k.slice(1) + ": " + value
    }

    // высота всегда одна: место под строку «ощущается как» учтено, даже когда её нет
    implicitHeight: Math.max(right.implicitHeight, bigTemp.implicitHeight + Math.ceil(normal.height) + Math.ceil(small.height)) + Kirigami.Units.largeSpacing * 2
    FontMetrics { id: normal; font.family: bigTemp.font.family; font.pointSize: Kirigami.Theme.defaultFont.pointSize }
    FontMetrics { id: small; font.family: bigTemp.font.family; font.pointSize: Kirigami.Theme.smallFont.pointSize }
    radius: Kirigami.Units.cornerRadius
    color: Qt.alpha(Kirigami.Theme.textColor, 0.06)

    RowLayout {
        id: row
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        WeatherIcon {
            source: card.skyIcon
            Layout.preferredWidth: Kirigami.Units.iconSizes.large * 1.15
            Layout.preferredHeight: Layout.preferredWidth
        }
        // тексты с сайта не интерпретируем как HTML
        ColumnLayout {
            Layout.fillWidth: true
            Layout.preferredWidth: 1
            Layout.minimumWidth: bigTemp.implicitWidth
            spacing: 0
            WText {
                id: bigTemp
                // в моноширинном шрифте пробел перед градусом слишком широкий
                text: customFont ? S.tempBig(card.cur.temp, card.units.temp).replace(" °", "°") : S.tempBig(card.cur.temp, card.units.temp)
                font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2
                font.bold: true
            }
            // идут осадки — пишем, какие; небо тогда в подсказке. Всегда одна строка.
            WText {
                id: sky
                Layout.fillWidth: true
                Layout.preferredHeight: Math.ceil(normal.height)
                verticalAlignment: Text.AlignVCenter
                // длинное описание чуть мельче, а не обрезано; карточка при этом не меняет размер
                fontSizeMode: Text.HorizontalFit
                minimumPointSize: Kirigami.Theme.smallFont.pointSize
                elide: Text.ElideRight
                text: card.cur.phenomena || card.skyText
                readonly property string tip: (card.cur.phenomena ? card.cur.phenomena + "\n" + card.skyText : truncated ? text : "")
                HoverHandler { id: skyHover }
                QQC2.ToolTip.visible: skyHover.hovered && QQC2.ToolTip.text !== ""
                QQC2.ToolTip.delay: 300
                QQC2.ToolTip.text: tip + (tip && card.fogTip ? "\n" : "") + card.fogTip
            }
            WText {
                // rp5 показывает «ощущается как» не всегда: без значения строки нет
                visible: typeof card.cur.feels === "number"
                Layout.fillWidth: true
                elide: Text.ElideRight
                opacity: 0.75
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                text: visible ? card.tr("feels") + " " + S.temp(card.cur.feels, card.units.temp) : ""
            }
        }
        Kirigami.Separator { Layout.fillHeight: true; opacity: 0.6 }
        ColumnLayout {
            id: right
            Layout.fillWidth: false
            spacing: Kirigami.Units.smallSpacing * 1.5
            GridLayout {
                columns: 2
                columnSpacing: Kirigami.Units.largeSpacing * 1.5
                rowSpacing: Kirigami.Units.smallSpacing * 1.5
                // ветер: стрелка направления
                DetailTile {
                    colW: 4.7
                    value: card.calm ? card.tr("calm")
                        : (!card.hasDeg && card.cur.wind_dir ? card.cur.wind_dir + " " : "") + S.wind(card.cur.wind, card.units.wind, card.lang).split(" ").slice(0, 2).join(" ")  // «6 баллов» без «по Бофорту»
                    tip: card.line("wind", card.calm ? card.tr("calm") : (card.cur.wind_dir ? card.cur.wind_dir + ", " : "")
                                           + S.wind(card.cur.wind, card.units.wind, card.lang))
                         + (card.cur.gust ? "\n" + card.line("gusts", S.wind(card.cur.gust, card.units.wind, card.lang)) : "")
                    WindArrow { anchors.centerIn: parent; width: parent.width * 0.85; visible: card.hasDeg && !card.calm
                                deg: card.hasDeg ? card.cur.wind_deg : 0 }
                    CalmMark { anchors.centerIn: parent; width: parent.width * 0.9; visible: card.calm }
                    WText { anchors.centerIn: parent; visible: !card.hasDeg && !card.calm; text: "≋"; textFormat: Text.PlainText
                                             font.pixelSize: parent.height * 0.8 }
                }
                // влажность: капля, заполненная по проценту; в подсказке — и точка росы
                DetailTile {
                    colW: 4.2
                    value: card.hasHum ? card.cur.humidity + " %" : "—"
                    tip: card.line("humidity", value) + (card.dew !== null ? "\n" + card.line("dew", S.temp(card.dew, card.units.temp)) : "")
                    HumidityDrop { anchors.fill: parent; percent: card.hasHum ? card.cur.humidity : 0 }
                }
                // давление: барометр со стрелкой
                DetailTile {
                    colW: 4.7
                    value: S.pressureShort(card.cur.pressure, card.units.press, card.lang)
                    tip: card.line("pressure", S.pressure(card.cur.pressure, card.units.press, card.lang))
                    PressureGauge { anchors.fill: parent; mmhg: typeof card.cur.pressure === "number" ? card.cur.pressure : 760 }
                }
                // осадки: какие именно — словами под температурой и в подсказке
                DetailTile {
                    colW: 4.2
                    value: card.cur.phenomena ? card.tr("wet") : card.tr("dry")
                    tip: S.precipTip(card.cur.phenomena || "", card.hour, card.units.temp, card.lang, card.openMeteo ? "" : "Open-Meteo")
                         + (card.nationalToday ? "\n" + card.nationalToday : "")
                    PrecipCloud { anchors.fill: parent; wet: !!card.cur.phenomena }
                }
            }
            // когда обновлено и ссылка на источник; полностью — в подсказках
            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                WText {
                    textFormat: Text.PlainText
                    text: card.age + " ·"
                    opacity: 0.6
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    HoverHandler { id: ageHover }
                    QQC2.ToolTip.visible: ageHover.hovered
                    QQC2.ToolTip.delay: 400
                    QQC2.ToolTip.text: card.tr("updated") + " " + card.age
                }
                WText {
                    textFormat: Text.PlainText
                    text: card.openMeteo ? "Open-Meteo" : "rp5"
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    font.underline: srcHover.hovered
                    color: srcHover.hovered ? Kirigami.Theme.linkColor : Kirigami.Theme.textColor
                    opacity: srcHover.hovered ? 1 : 0.6
                    Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                    Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                    HoverHandler { id: srcHover; cursorShape: Qt.PointingHandCursor }
                    TapHandler { onTapped: Qt.openUrlExternally(card.sourceUrl) }
                    QQC2.ToolTip.visible: srcHover.hovered
                    QQC2.ToolTip.delay: 400
                    QQC2.ToolTip.text: card.tr(card.openMeteo ? "src_om" : "source")
                }
            }
        }
    }
}
