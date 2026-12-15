"""WSGI application with routing and middleware composition."""
from .routing import Router
from .requests import Request
from .responses import Response
class Application:
    def __init__(self): self.router=Router(); self.middleware=[]
    def route(self,method,path):
        def decorator(handler): self.router.add(method,path,handler); return handler
        return decorator
    def get(self,path): return self.route("GET",path)
    def post(self,path): return self.route("POST",path)
    def put(self,path): return self.route("PUT",path)
    def delete(self,path): return self.route("DELETE",path)
    def add_middleware(self,middleware): self.middleware.append(middleware); return self
    def dispatch(self,request):
        found=self.router.match(request.method,request.path)
        if not found: return Response.json({"error":"Not Found"},404)
        handler,params=found; result=handler(request,**params)
        return result if isinstance(result,Response) else Response(result if isinstance(result,(str,bytes)) else str(result))
    def __call__(self,environ,start_response):
        request=Request.from_environ(environ); handler=lambda req:self.dispatch(req)
        for middleware in reversed(self.middleware):
            next_handler=handler; handler=lambda req,m=middleware,n=next_handler:m(req,n)
        response=handler(request)
        if not isinstance(response,Response): response=Response(str(response))
        return response.wsgi(start_response)
