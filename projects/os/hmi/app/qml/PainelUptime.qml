import QtQuick
import Cronos

// Painel do marco 0.1: tempo de atividade lido do Core.
Item {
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
            font.pixelSize: Core.estado === Core.Disponivel ? 96 : 40
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Core.fonte ? "Fonte: " + Core.fonte : " "
            color: "#211933"
            opacity: 0.6
            font.pixelSize: 20
        }
    }
}
