from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import ApplicationCatalog, InstallLog
from .agents import get_agent
from .sn_excel import append_request


@api_view(['GET'])
def catalog(request):
    apps= ApplicationCatalog.objects.order_by("app_name")
    data= [{"app_name": app.app_name, "versions": app.version_list() ,"description":app.description} for app in apps]
    return Response(data)


@api_view(['GET'])
def logs(request):
    app= request.query_params.get("app")
    qs= InstallLog.objects.select_related("app").order_by("-timestamp")[:200]
    if app:
        qs= qs.filter(app__app_name=app)

    out= [{
        "timestamp": l.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "app": l.app.app_name if l.app else None,
        "version": l.version,
        "status": l.status,
        "user_prompt": l.user_prompt
    } for l in qs]
    return Response(out)

@api_view(['POST'])
def install_direct(request):
    """Direct (non-agent) install trigger (UI button can use this)."""
    app_name= request.data.get("app_name")
    version= request.data.get("version")
    note= request.data.get("note", "")

    if not app_name or not version:
        return Response({"detail": "app_name and version required"}, status=400)
    
    from .models import ApplicationCatalog
    app= ApplicationCatalog.objects.filter(app_name=app_name).first()
    if not app:
        return Response({"detail": "App not found"}, status= 404)
    if version not in app.version_list():
        return Response({"detail": "Version not available"}, status = 400)
    req_id = append_request(note or f"Install {app_name} {version}", app_name, version, status="Installed")
    InstallLog.objects.create(user_prompt=note, app=app, version=version, status="Installed")
    return Response({"message": f"Installed (simulated) {app_name} {version}", "request_id": req_id})


@api_view(['POST'])
def agent_entry(request):
    """Unified agent endpoint. Body{"input":"<user message>"}"""
    text=request.data.get("input", "").strip()
    if not text:
        return Response({"detail": "Input required"}, status=400)
    agent= get_agent()
    result = agent.invoke({"input": text, "chat_history": []})
    return Response({"output": result["output"]})
