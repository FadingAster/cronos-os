import QtQuick

// Botão das telas de teste. A HMI do produto terá componentes próprios (DESIGN.md).
Rectangle {
    id: botao
    property string texto
    property bool habilitado
    signal acionado

    width: 254
    height: 56
    radius: height / 2
    color: habilitado ? "#7835D5" : "#DDD8EA"
    Accessible.role: Accessible.Button
    Accessible.name: texto
    Accessible.onPressAction: if (habilitado) acionado()

    Text {
        anchors.centerIn: parent
        text: botao.texto
        color: botao.habilitado ? "white" : "#8A84A0"
        font.pixelSize: Math.round(botao.height * 0.4)
    }
    TapHandler {
        enabled: botao.habilitado
        onTapped: botao.acionado()
    }
}
