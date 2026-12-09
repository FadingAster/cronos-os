#include "carroceriaclient.h"
#include "coreclient.h"
#include "portasclient.h"

#include <QDBusConnection>
#include <QGuiApplication>
#include <QQmlApplicationEngine>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    CoreClient core(QDBusConnection::sessionBus());
    PortasClient portas(QDBusConnection::sessionBus());
    CarroceriaClient carroceria(QDBusConnection::sessionBus());
    qmlRegisterSingletonInstance("Cronos", 1, 0, "Core", &core);
    qmlRegisterSingletonInstance("Cronos", 1, 0, "Portas", &portas);
    qmlRegisterSingletonInstance("Cronos", 1, 0, "Carroceria", &carroceria);
    QQmlApplicationEngine engine;
    engine.load(QUrl(QStringLiteral("qrc:/Main.qml")));
    if (engine.rootObjects().isEmpty())
        return 1;
    return app.exec();
}
