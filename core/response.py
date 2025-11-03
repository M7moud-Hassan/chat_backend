from rest_framework.response import Response
from rest_framework.views import exception_handler
from django.utils.translation import gettext_lazy as _

def custom_response(message=None, data=None, http_status=200,action=None,name=None,is_serilzer=False):
    if action:
        if action == 'post' or action == 'POST' :
            message = f"{name} {_('created successfully')}"
            http_status = 201
        elif action == 'put' or action == 'PUT':
            message =f"{name} {_('updated successfully')}"
            http_status = 200
        elif action == 'patch' or action == 'PATCH':
            message =f"{name} {_('updated successfully')}"
            http_status = 200
        elif action == 'delete' or action == 'DELETE':
            message =f"{name} {_('deleted successfully')}"
            http_status = 204
        else:
            message = _('data')
            http_status = 200
    if is_serilzer:
        return {
            "status": http_status,
            "response": data,
            "message": message
        }
    else:
        return Response({
            "status": http_status,
            "response": data,
            "message": message
        }, status=http_status)

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    error_message = ""
    isList=True
    if response is not None:
        if isinstance(response.data, list):
            error_message = str(response.data[0])
        else:
            for key, value in response.data.items():
                if type(value) is list:
                    error_message += f"{key}: {', '.join([str(e) for e in value])}; "
                else:
                    error_message+=" "+str(value)
                    isList=False
            error_message = error_message.strip().rstrip(';')
        return Response({
            'status': response.status_code,
            'message': error_message,
            'response': response.data if isList else {list(response.data.items())[0][0]: [list(response.data.items())[0][1]]}
        },status=response.status_code)
    return Response({
        'status': 400,
        'message': str(exc),
        'response': None
    }, status=400)
