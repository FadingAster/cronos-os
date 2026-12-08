// Imprime a direção da luz e a posição/direção da câmera da pose dianteira-34 da cena.qml.
import QtQuick
import QtQuick3D
Rectangle {
    property var poses: ["vetores"]
    property string pose: "vetores"
    property bool girar: false
    View3D {
        anchors.fill: parent
        Node {
            y: 0.65; eulerRotation.y: -135
            Node { eulerRotation.x: -12
                PerspectiveCamera { id: cam; z: 11.5; fieldOfView: 30; clipNear: 0.1; clipFar: 100 } }
        }
        DirectionalLight { id: luz; eulerRotation: Qt.vector3d(-55, -30, 0) }
    }
    Timer { interval: 300; running: true; onTriggered: {
        console.log("LUZ_FORWARD", luz.forward.x, luz.forward.y, luz.forward.z)
        console.log("CAM_POS", cam.scenePosition.x, cam.scenePosition.y, cam.scenePosition.z)
        console.log("CAM_FORWARD", cam.forward.x, cam.forward.y, cam.forward.z)
    } }
}
