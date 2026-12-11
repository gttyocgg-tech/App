from android import PythonService

class DarkfarmService(PythonService):
    def startCommand(self, intent, flags, startId):
        return 1
