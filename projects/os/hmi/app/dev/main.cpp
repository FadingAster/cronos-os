#include "simuladorclient.h"

#include <QDBusConnection>
#include <QGuiApplication>
#include <QQmlApplicationEngine>

// Painel de desenvolvimento (OS-006): janela própria, ao lado da HMI, para mexer no
// veículo virtual e injetar falhas. Não faz parte da HMI do produto.
int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    SimuladorClient simulador(QDBusConnection::sessionBus());
    qmlRegisterSingletonInstance("CronosDev", 1, 0, "Simulador", &simulador);
    QQmlApplicationEngine engine;
    engine.load(QUrl(QStringLiteral("qrc:/PainelDev.qml")));
    if (engine.rootObjects().isEmpty())
        return 1;
    return app.exec();
}
