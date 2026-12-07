from uuid import UUID
from typing import Optional
from decimal import Decimal
from app.core.exceptions.exception import (CartNotFoundException,CartItemNotFoundException,
                                           ProductNotFoundException,AppException)
from app.domain.interfaces.cart_interface import ICartRepository 
from app.presentation.schemas.base import CartResponse,CartItemDisplay


class CartService:
    def __init__(self,repository:ICartRepository):
        self.repository = repository
        self.session = self.repository.session


    async def get_cart(self, cart_id: Optional[UUID])-> CartResponse:
        cart = await self.repository.getCartWithItems(cart_id)
        if cart is None:
            raise CartNotFoundException()
        
        return await self._build_cart_response(cart)

        

    async def get_or_create_cart(self,cart_id:UUID):
        existing_cart = await self.repository.findById(cart_id)
        print("cart is reach here",existing_cart)
        if existing_cart is None:
            return await self.repository.create_cart()
        return existing_cart

    async def add_to_cart(self, cart_id:UUID | None,vehicle_id:UUID | None, product_id:UUID | None,quantity:int = 1, colour:Optional[str] = None):
        existing_cart = await self.get_or_create_cart(cart_id=cart_id)
        
        cart_item = await self.repository.addToCart(
            product_id=product_id,
            vehicle_id=vehicle_id,
            cart_id=existing_cart.id,
            quantity=quantity,
            color=colour)
        if cart_item is None:
            raise ProductNotFoundException()
        await self.session.commit()
        await self.session.refresh(existing_cart)

        return existing_cart


    async def get_total_price(self,cart_id:UUID):
        cart_items = await self.repository.getCartWithItems(cart_id)
        if cart_items is None:
            raise CartNotFoundException()
        total_price = 0
        for item in cart_items:
            subtotal = item.subtotal
            total_price+=subtotal   
        return total_price
    

    async def merge_cart(self, user_id: UUID, guest_cart_id: UUID | None):
        # 1. Get the user's cart
        user_cart = await self.repository.findCartByUserId(user_id)
        # 2. If the user doesn't have a cart, create one and link it to

        if user_cart is None:
            user_cart = await self.repository.create_cart()
            user_cart.user_id = user_id  # Link this session cart permanently to the user
            self.session.add(user_cart)  # Ensure it is tracked by the session
            await self.session.flush()
        
        #  Nothing to merge
        if not guest_cart_id or guest_cart_id == user_cart.id:
            await self.session.commit()
            await self.session.refresh(user_cart)
            return user_cart
        # 3. Pull the guest cart items
        guest_cart = await self.repository.findById(guest_cart_id)
        if guest_cart is None:
            await self.session.commit()
            await self.session.refresh(user_cart)
            return user_cart
        
        # If the cookie cart already belongs to a DIFFERENT authenticated user, DO NOT MERGE OR DELETE IT.
        if guest_cart.user_id is not None and guest_cart.user_id != user_id:
            await self.session.commit()
            await self.session.refresh(user_cart)
            return user_cart

        # 4. Merge items from the guest cart into the user's cart      
        for guest_item in guest_cart.cart_items:
            existing_item = await self.repository.findExistingCartItemByProductId(
            cart_id=user_cart.id,
            product_id=guest_item.product_id,
            vehicle_id=guest_item.vehicle_id,
        )
            if existing_item:
                # If the item already exists in the user's cart, just update the quantity
                existing_item.quantity += guest_item.quantity
            else:
                await self.repository.addToCart(
                    product_id=guest_item.product_id,
                    vehicle_id=guest_item.vehicle_id,
                    quantity=guest_item.quantity,
                    cart_id=user_cart.id,
                )

         # 7. Delete the old guest cart
        await self.repository.delete_cart(guest_cart_id)
         # 8. Save everything      
        await self.session.commit()
        await self.session.refresh(user_cart)
        return user_cart


    async def decrease_item_quantity(self,cart_id:UUID,item_id:UUID | None):
        existing_cart = await self.repository.findById(cart_id)
        if existing_cart is None:
            raise CartNotFoundException()
        cart_item = await self.repository.getExistingCartItem(cart_id=cart_id,cart_item_id=item_id)
        if cart_item is None:
            raise ProductNotFoundException()
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
        else:
            await self.repository.delete_cart_item(cart_item.id)
        await self.session.commit()
        updated_cart = await self.repository.getCartWithItems(
        cart_id
    )
        if updated_cart is None:
            raise CartNotFoundException()
    
        return await self._build_cart_response(existing_cart)
    
    async def increase_item_quantity(self,cart_id:UUID,item_id:UUID | None):
        existing_cart = await self.repository.findById(cart_id)
        if existing_cart is None:
            raise CartNotFoundException()
        cart_item = await self.repository.getExistingCartItem(cart_id=cart_id,cart_item_id=item_id)
        if cart_item is None:
            raise CartItemNotFoundException()
        cart_item.quantity += 1
        
        await self.session.commit()
        updated_cart = await self.repository.getCartWithItems(
        cart_id
    )
        if updated_cart is None:
            raise CartNotFoundException()
    
        return await self._build_cart_response(existing_cart)


    async def clear_cart(self,cart_id:UUID):
        existing_cart = await self.repository.findById(cart_id)
        if existing_cart is None:
            raise CartNotFoundException()
        await self.repository.clear_cart_items(cart_id)
        await self.session.commit()
        await self.session.refresh(existing_cart)
        return existing_cart
    
    async def remove_item_from_cart(self,cart_id:UUID,cart_item_id:UUID | None):
        cart_item = await self.repository.getExistingCartItem(cart_id=cart_id,cart_item_id=cart_item_id)
        if cart_item is None:
            raise CartItemNotFoundException()
        await self.repository.delete_cart_item(cart_item.id)
        await self.session.commit()
        updated_cart = await self.repository.getCartWithItems(
        cart_id
    )
        if updated_cart is None:
            raise CartNotFoundException()
        return await self._build_cart_response(updated_cart)

    async def _build_cart_response(
        self,
        cart,
    ) -> CartResponse:

        items: list[CartItemDisplay] = []
        total = Decimal("0")

        for item in cart.cart_items:
            if item.item_type == "product" and item.product:
                price = item.product.price
                name = item.product.title
                image = (
                    item.product.images[0]
                    if item.product.images
                    else None
                )

            elif item.item_type == "vehicle" and item.vehicle:
                price = item.vehicle.price
                name = (
                        f"{item.vehicle.make} "
                        f"{item.vehicle.model} "
                        f"{item.vehicle.year}"
                    )
                image = (
                        item.vehicle.images[0]
                        if item.vehicle.images
                        else None
                    )
                
            else:
                raise AppException(
                    status_code=400,
                    error_code="INVALID_CART_ITEM",
                    message="Invalid cart item",
                )
            subtotal = price * item.quantity
            total += subtotal

            items.append(
                CartItemDisplay(
                    id=item.id,
                    item_id=(
                        item.product_id
                        if item.product_id
                        else item.vehicle_id
                    ),
                    item_type=item.item_type,
                    name=name,
                    image=image,
                    price=price,
                    quantity=item.quantity,
                    colour=item.colour,
                    subtotal=subtotal,
                )
            )

        return CartResponse(
                id=cart.id,
                items=items,
                total=total,
            )