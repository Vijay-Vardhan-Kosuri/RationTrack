import logging

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


class BusinessRuleViolation(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Business rule validation failed."
    default_code = "business_rule_violation"


class InsufficientStockError(BusinessRuleViolation):
    default_detail = "Insufficient stock available for this operation."
    default_code = "insufficient_stock"


class DuplicateOperationError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Duplicate operation detected."
    default_code = "duplicate_operation"


class UnauthorizedScopeError(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = (
        "You do not have permission to access records in this organizational scope."
    )
    default_code = "unauthorized_scope"


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict) and "detail" in detail:
            message = detail["detail"]
        elif isinstance(detail, list) and detail:
            message = str(detail[0])
        else:
            message = "Request could not be processed."
        response.data = {
            "success": False,
            "error": {
                "code": getattr(exc, "default_code", "error"),
                "message": str(message),
                "details": detail,
            },
        }
    else:
        logger.exception("Unhandled exception in API view", exc_info=exc)
    return response
