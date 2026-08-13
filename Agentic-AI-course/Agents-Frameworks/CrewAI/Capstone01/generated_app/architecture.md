```markdown
# E-commerce System Design

## Data Model

### Product Schema
```json
{
  "id": "string",          // Unique identifier for the product
  "name": "string",        // Name of the product
  "description": "string", // Description of the product
  "price": "number",       // Price of the product
  "stock": "number",       // Available stock quantity
  "category": "string",    // Category of the product
  "imageUrl": "string"     // URL of the product image
}
```

### Order Schema
```json
{
  "id": "string",                  // Unique identifier for the order
  "customerId": "string",          // ID of the customer who placed the order
  "products": [                     // List of products in the order
    {
      "productId": "string",       // ID of the product
      "quantity": "number"         // Quantity of the product ordered
    }
  ],
  "totalAmount": "number",         // Total amount for the order
  "status": "string",              // Status of the order (e.g., pending, completed)
  "createdAt": "string",           // Timestamp of order creation
  "updatedAt": "string"            // Timestamp of last update
}
```

## API Endpoints

### Catalog Endpoints

#### 1. Get All Products
- **Method**: GET
- **Path**: /api/products
- **Request**: 
  - No request body
- **Response**:
```json
[
  {
    "id": "1",
    "name": "Product A",
    "description": "Description of Product A",
    "price": 29.99,
    "stock": 100,
    "category": "Electronics",
    "imageUrl": "http://example.com/product-a.jpg"
  },
  ...
]
```

#### 2. Get Product by ID
- **Method**: GET
- **Path**: /api/products/{id}
- **Request**: 
  - No request body
- **Response**:
```json
{
  "id": "1",
  "name": "Product A",
  "description": "Description of Product A",
  "price": 29.99,
  "stock": 100,
  "category": "Electronics",
  "imageUrl": "http://example.com/product-a.jpg"
}
```

### Order Endpoints

#### 1. Create Order
- **Method**: POST
- **Path**: /api/orders
- **Request**:
```json
{
  "customerId": "123",
  "products": [
    {
      "productId": "1",
      "quantity": 2
    }
  ]
}
```
- **Response**:
```json
{
  "id": "order-1",
  "customerId": "123",
  "products": [
    {
      "productId": "1",
      "quantity": 2
    }
  ],
  "totalAmount": 59.98,
  "status": "pending",
  "createdAt": "2023-10-01T12:00:00Z",
  "updatedAt": "2023-10-01T12:00:00Z"
}
```

#### 2. Get Order by ID
- **Method**: GET
- **Path**: /api/orders/{id}
- **Request**: 
  - No request body
- **Response**:
```json
{
  "id": "order-1",
  "customerId": "123",
  "products": [
    {
      "productId": "1",
      "quantity": 2
    }
  ],
  "totalAmount": 59.98,
  "status": "pending",
  "createdAt": "2023-10-01T12:00:00Z",
  "updatedAt": "2023-10-01T12:00:00Z"
}
```

## UI Screens

### Screen List and Flow
1. **Home Screen**
   - Displays a list of products
   - Option to view product details

2. **Product Detail Screen**
   - Shows product information
   - Option to add product to cart

3. **Cart Screen**
   - Displays products added to the cart
   - Option to proceed to checkout

4. **Checkout Screen**
   - Displays order summary
   - Option to place the order

5. **Order Confirmation Screen**
   - Displays order details and confirmation message

## Example Payloads

### Example Product Payload
```json
{
  "id": "1",
  "name": "Product A",
  "description": "Description of Product A",
  "price": 29.99,
  "stock": 100,
  "category": "Electronics",
  "imageUrl": "http://example.com/product-a.jpg"
}
```

### Example Order Payload
```json
{
  "id": "order-1",
  "customerId": "123",
  "products": [
    {
      "productId": "1",
      "quantity": 2
    }
  ],
  "totalAmount": 59.98,
  "status": "pending",
  "createdAt": "2023-10-01T12:00:00Z",
  "updatedAt": "2023-10-01T12:00:00Z"
}
```
```