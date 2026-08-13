import React, { useEffect, useState } from 'react';

const App = () => {
  const [products, setProducts] = useState([]);
  const [order, setOrder] = useState({ customerId: '123', products: [] });
  const [orderStatus, setOrderStatus] = useState(null);
  const [orderId, setOrderId] = useState('');

  useEffect(() => {
    fetch('http://localhost:8000/api/products')
      .then(response => response.json())
      .then(data => setProducts(data));
  }, []);

  const createOrder = () => {
    fetch('http://localhost:8000/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(order),
    })
      .then(response => response.json())
      .then(data => {
        setOrderId(data.id);
        setOrderStatus(data.status);
      });
  };

  const getOrderStatus = () => {
    fetch(`http://localhost:8000/api/orders/${orderId}`)
      .then(response => response.json())
      .then(data => setOrderStatus(data.status));
  };

  return (
    <div>
      <h1>Product List</h1>
      <ul>
        {products.map(product => (
          <li key={product.id}>
            <h2>{product.name}</h2>
            <p>{product.description}</p>
            <p>Price: ${product.price}</p>
            <button onClick={() => setOrder(prev => ({
              ...prev,
              products: [...prev.products, { productId: product.id, quantity: 1 }]
            }))}>Add to Cart</button>
          </li>
        ))}
      </ul>
      <button onClick={createOrder}>Create Order</button>
      <input 
        type="text" 
        placeholder="Enter Order ID" 
        value={orderId} 
        onChange={e => setOrderId(e.target.value)} 
      />
      <button onClick={getOrderStatus}>Get Order Status</button>
      {orderStatus && <p>Order Status: {orderStatus}</p>}
    </div>
  );
};

export default App;