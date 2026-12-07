class AppException(Exception):
    status_code = 400
    error_code = "APP_ERROR"
    default_message = "An error occurred"

    def __init__(
        self,
        message: str | None = None,
        error_code: str | None = None,
        status_code: int | None = None,
    ):
        self.message = message or self.default_message
        self.error_code = error_code or self.error_code
        self.status_code = (
            status_code
            if status_code is not None
            else self.status_code
        )

        super().__init__(self.message)


class DuplicateEmailException(AppException):
    status_code = 409
    error_code = "DUPLICATE_EMAIL"
    default_message = "Email already exists"


class UserNotFoundException(AppException):
    status_code = 404
    error_code = "INVALID_USER"
    default_message = "Invalid user or password"


class CartNotFoundException(AppException):
    status_code = 404
    error_code = "CART_NOT_FOUND"
    default_message = "Cart does not exist"


class ItemExistsException(AppException):
    status_code = 409
    error_code = "  ITEM_ALREADY_EXISTS"
    default_message = "Product already exists"

class ProductNotFoundException(AppException):
    status_code = 404
    error_code = "PRODUCT_NOT_FOUND"
    default_message = "Product does not exist"

class CartItemNotFoundException(AppException):
    status_code = 404
    error_code = "CART_ITEM_NOT_FOUND"
    default_message = "Cart item does not exist"


class InsufficientStockException(AppException):
    status_code = 400
    error_code = "INSUFFICIENT_STOCK"
    default_message = (
        "Not enough stock available for the requested quantity"
    )


class PaymentTypeException(AppException):
    status_code = 400
    error_code = "INVALID_PAYMENT_METHOD"
    default_message = "Invalid payment method"


class TokenErrorException(AppException):
    status_code = 401
    error_code = "TOKEN_ERROR"
    default_message = (
        "Error occurred generating token or token is invalid"
    )


class AuthorizationError(AppException):
    status_code = 403
    error_code = "AUTHORIZATION_ERROR"
    default_message = "Permission denied"


class NotFoundError(AppException):
    status_code = 404
    error_code = "NOT_FOUND"
    default_message = "Resource not found"


class AuthenticationError(AppException):
    status_code = 401
    error_code = "AUTHENTICATION_ERROR"
    default_message = "Authentication failed"

class OutOfStock(AppException):
    status_code = 404
    error_code = "OUT_OF_STOCK"
    default_message = "Product purchase is out of stock"