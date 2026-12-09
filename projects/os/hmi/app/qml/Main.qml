import QtQuick
import QtQuick.Window

// Janela de testes: uptime (marco 0.1) e portas do veículo virtual (OS-005).
// Não é a Home aprovada em DESIGN.md.
Window {
    width: 1280
    height: 720
    visible: true
    title: "Cronos OS · telas de teste"
    color: "#F8F7FC"

    Row {
        anchors.fill: parent
        anchors.bottomMargin: 64

        PainelUptime {
            width: parent.width / 2
            height: parent.height
        }
        PainelPortas {
            width: parent.width / 2
            height: parent.height
        }
    }

    Text {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: 24
        text: "Telas de teste · leitura real do Cronos Core por D-Bus · não é a Home"
        color: "#211933"
        opacity: 0.5
        font.pixelSize: 16
    }
}
