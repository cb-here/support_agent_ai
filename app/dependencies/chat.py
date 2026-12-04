from fastapi import Request

def get_chatbot(request: Request):
    return request.app.state.chatbot


def get_refund_graph(request: Request):
    return request.app.state.refund_graph