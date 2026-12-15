from wsgiref.simple_server import make_server
from BinerEx.web.backend.app import Application
from BinerEx.web.backend.responses import Response

app=Application()

@app.get("/")
def index(request):
    return Response.html("<h1>Hello from BinerEx 2.0.0</h1>")

if __name__=="__main__":
    with make_server("127.0.0.1",8000,app) as server:
        print("Serving http://127.0.0.1:8000")
        server.serve_forever()
