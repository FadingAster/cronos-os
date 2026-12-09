import QtQuick
import QtQuick.Window

// Janela de testes: uptime (marco 0.1), portas (OS-005), vidros e porta-malas (OS-007) do
// veículo virtual. Não é a Home aprovada em DESIGN.md.
Window {
    width: 1280
    height: 720
    visible: true
    title: "Cronos OS · telas de teste"
    color: "#F8F7FC"

    Row {
        anchors.fill: parent
        anchors.topMargin: 12
        anchors.bottomMargin: 52

        Column {
            width: parent.width / 2
            height: parent.height

            PainelUptime {
                width: parent.width
                height: 210
            }
            PainelPortas {
                width: parent.width
                height: parent.height - 210
            }
        }
        PainelCarroceria {
            width: parent.width / 2
            height: parent.height
        }
    }

    Text {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: 20
        text: "Telas de teste · leitura real do Cronos Core por D-Bus · não é a Home"
        color: "#211933"
        opacity: 0.5
        font.pixelSize: 16
    }
}
