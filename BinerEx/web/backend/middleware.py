"""Middleware composition and response header injection."""
def compose(*middleware):
    def apply(request,endpoint):
        handler=endpoint
        for item in reversed(middleware):
            next_handler=handler; handler=lambda req,m=item,n=next_handler:m(req,n)
        return handler(request)
    return apply
def add_header(name,value):
    def middleware(request,next_handler):
        response=next_handler(request); response.headers[name]=value; return response
    return middleware
