import QtQuick
import QtQuick.Window
import Cronos

// Tela de teste do marco 0.1. Não é a Home aprovada em DESIGN.md.
Window {
    width: 1280
    height: 720
    visible: true
    title: "Cronos OS · fundação 0.1"
    color: "#F8F7FC"

    function duracao(segundos) {
        const t = Math.floor(segundos)
        const h = Math.floor(t / 3600)
        const m = Math.floor(t % 3600 / 60)
        return h + ":" + String(m).padStart(2, "0") + ":" + String(t % 60).padStart(2, "0")
    }

    function rotulo() {
        switch (Core.estado) {
        case Core.Disponivel: return duracao(Core.uptime)
        case Core.Indisponivel: return "Dado indisponível"
        case Core.SemConexao: return "Sem conexão com o Core"
        default: return "Aguardando o Core"
        }
    }

    Column {
        anchors.centerIn: parent
        spacing: 16

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "Tempo de atividade do sistema"
            color: "#211933"
            font.pixelSize: 28
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: rotulo()
            color: Core.estado === Core.Disponivel ? "#7835D5" : "#211933"
            font.pixelSize: Core.estado === Core.Disponivel ? 96 : 48
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Core.fonte ? "Fonte: " + Core.fonte : " "
            color: "#211933"
            opacity: 0.6
            font.pixelSize: 20
        }
    }

    Text {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: 24
        text: "Tela de teste do marco 0.1 · leitura real do Cronos Core por D-Bus"
        color: "#211933"
        opacity: 0.5
        font.pixelSize: 16
    }
}
