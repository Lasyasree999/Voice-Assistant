from backend.services.zapier_service import zapier_service
def execute_workflow(payload):
    return zapier_service.trigger_webhook(payload)
