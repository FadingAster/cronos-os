import QtQuick
import Cronos

// Painel provisório das portas (OS-005): estados, travas e o ciclo do comando.
// Sem 3D, animações ou acabamento visual nesta entrega.
Item {
    id: painel

    readonly property bool simulacao: Portas.portas.some(p => p.fonte === "simulator")
    readonly property bool podeComandar: Portas.conexao === Portas.Conectado
                                         && Portas.comando !== Portas.Pendente
    readonly property var nomes: ({
        "door.front_left": "Dianteira esquerda",
        "door.front_right": "Dianteira direita",
        "door.rear_left": "Traseira esquerda",
        "door.rear_right": "Traseira direita"
    })
    readonly property var motivos: ({
        "unavailable": "fonte indisponível",
        "unsafe_condition": "condição segura não confirmada",
        "sem_conexao": "sem conexão com o Core",
        "sem_veiculo": "veículo virtual não ativo no Core"
    })

    function textoConexao() {
        switch (Portas.conexao) {
        case Portas.Conectado: return "Conectado ao Core"
        case Portas.SemVeiculo: return "Veículo virtual não ativo no Core"
        case Portas.SemConexao: return "Sem conexão com o Core"
        default: return "Aguardando o Core"
        }
    }

    function textoAbertura(p) {
        if (p.status !== "available") return "Dado indisponível"
        return p.aberta === "open" ? "Aberta" : p.aberta === "closed" ? "Fechada" : "Abertura desconhecida"
    }

    function textoTrava(p) {
        if (p.status !== "available") return " "
        return p.trava === "locked" ? "Travada" : p.trava === "unlocked" ? "Destravada" : "Trava desconhecida"
    }

    function textoComando() {
        const acao = Portas.acao === "Lock" ? "Travar" : "Destravar"
        switch (Portas.comando) {
        case Portas.Pendente: return acao + ": aguardando confirmação do Core…"
        case Portas.Confirmado: return acao + ": confirmado pelo Core"
        case Portas.Rejeitado: return acao + ": rejeitado (" + (motivos[Portas.motivo] || Portas.motivo) + ")"
        case Portas.SemConfirmacao: return acao + ": sem confirmação do Core; acima, o estado lido agora"
        default: return " "
        }
    }

    component Botao: Rectangle {
        id: botao
        property string texto
        property bool habilitado
        signal acionado

        width: 254
        height: 56
        radius: 28
        color: habilitado ? "#7835D5" : "#DDD8EA"
        Accessible.role: Accessible.Button
        Accessible.name: texto
        Accessible.onPressAction: if (habilitado) acionado()

        Text {
            anchors.centerIn: parent
            text: botao.texto
            color: botao.habilitado ? "white" : "#8A84A0"
            font.pixelSize: 22
        }
        TapHandler {
            enabled: botao.habilitado
            onTapped: botao.acionado()
        }
    }

    Column {
        anchors.centerIn: parent
        width: 520
        spacing: 16

        Row {
            spacing: 16
            Text {
                text: "Portas e travas"
                color: "#211933"
                font.pixelSize: 28
            }
            Rectangle {
                visible: painel.simulacao
                width: selo.implicitWidth + 24
                height: 36
                radius: 8
                color: "#F2B705"
                Text {
                    id: selo
                    anchors.centerIn: parent
                    text: "SIMULAÇÃO"
                    color: "#211933"
                    font.pixelSize: 18
                    font.bold: true
                }
            }
        }

        Text {
            text: textoConexao()
            color: "#211933"
            opacity: Portas.conexao === Portas.Conectado ? 0.6 : 1
            font.pixelSize: 20
        }

        Grid {
            columns: 2
            spacing: 12

            Repeater {
                model: Portas.portas
                Rectangle {
                    required property var modelData
                    width: 254
                    height: 104
                    radius: 12
                    color: "white"
                    border.width: 2
                    border.color: modelData.aberta === "open" ? "#7835D5" : "#DDD8EA"

                    Column {
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 4
                        Text {
                            text: painel.nomes[modelData.id]
                            color: "#211933"
                            opacity: 0.6
                            font.pixelSize: 16
                        }
                        Text {
                            text: painel.textoAbertura(modelData)
                            color: "#211933"
                            font.pixelSize: 22
                            font.bold: true
                        }
                        Text {
                            text: painel.textoTrava(modelData)
                            color: "#211933"
                            font.pixelSize: 18
                        }
                    }
                }
            }
        }

        Row {
            spacing: 12
            Botao {
                texto: "Travar"
                habilitado: painel.podeComandar
                onAcionado: Portas.travar()
            }
            Botao {
                texto: "Destravar"
                habilitado: painel.podeComandar
                onAcionado: Portas.destravar()
            }
        }

        Text {
            width: parent.width
            text: textoComando()
            color: Portas.comando === Portas.Rejeitado || Portas.comando === Portas.SemConfirmacao
                   ? "#B3261E" : "#211933"
            wrapMode: Text.Wrap
            font.pixelSize: 18
        }
    }
}
