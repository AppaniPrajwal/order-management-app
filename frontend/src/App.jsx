
import { useState } from "react";
import "./App.css";

const API_URL = "/api";//http://localhost:8000

function App() {
  // Authentication state
  const [token, setToken] = useState("");
  const [username, setUsername] = useState("");

  // Login form state
  const [loginUsername, setLoginUsername] = useState("");
  const [loginPassword, setLoginPassword] = useState("");

  // Order state
  const [orders, setOrders] = useState([]);
  const [product, setProduct] = useState("");
  const [amount, setAmount] = useState("");
  const [quantity, setQuantity] = useState(1);

  // UI state
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Login
  async function handleLogin(event) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      const response = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: loginUsername,
          password: loginPassword,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      // Save token in React state
      setToken(data.access_token);
      setUsername(loginUsername);

      setLoginPassword("");
      setSuccess("Login successful!");

      // Fetch only this user's orders
      await fetchOrders(data.access_token);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Fetch orders using JWT token
  async function fetchOrders(authToken) {
    try {
      setError("");

      const response = await fetch(`${API_URL}/orders`, {
        headers: {
          Authorization: `Bearer ${authToken}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to fetch orders");
      }

      setOrders(data);

    } catch (err) {
      setError(err.message);
    }
  }

  // Create order using JWT token
  async function handleSubmit(event) {
    event.preventDefault();

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      const response = await fetch(`${API_URL}/orders`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          product,
          amount: Number(amount),
          quantity: Number(quantity),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to create order");
      }

      setOrders((previousOrders) => [
        ...previousOrders,
        data.order,
      ]);

      setProduct("");
      setAmount("");
      setQuantity(1);

      setSuccess("Order created successfully!");

    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  // Logout
  function handleLogout() {
    setToken("");
    setUsername("");
    setOrders([]);
    setError("");
    setSuccess("");
    setLoginUsername("");
    setLoginPassword("");
  }

  // Login page
  if (!token) {
    return (
      <div className="container">
        <h1>Order Management</h1>

        <section className="form-section login-section">
          <h2>Login</h2>

          <form onSubmit={handleLogin}>
            <label>Username</label>
            <input
              type="text"
              value={loginUsername}
              onChange={(event) =>
                setLoginUsername(event.target.value)
              }
              placeholder="Enter username"
              required
            />

            <label>Password</label>
            <input
              type="password"
              value={loginPassword}
              onChange={(event) =>
                setLoginPassword(event.target.value)
              }
              placeholder="Enter password"
              required
            />

            <button type="submit" disabled={loading}>
              {loading ? "Logging in..." : "Login"}
            </button>
          </form>

          {error && <p className="error">{error}</p>}

          <div className="test-users">
            <p><strong>Test accounts</strong></p>
            <p>Alice: alice / alice123</p>
            <p>Bob: bob / bob123</p>
          </div>
        </section>
      </div>
    );
  }

  // Authenticated page
  return (
    <div className="container">
      <header className="dashboard-header">
        <div>
          <h1>Order Management</h1>
          <p>Welcome, <strong>{username}</strong></p>
        </div>

        <button className="logout-button" onClick={handleLogout}>
          Logout
        </button>
      </header>

      {error && <p className="error">{error}</p>}
      {success && <p className="success">{success}</p>}

      <section className="form-section">
        <h2>Create Order</h2>

        <form onSubmit={handleSubmit}>
          <label>Product</label>
          <input
            type="text"
            value={product}
            onChange={(event) => setProduct(event.target.value)}
            placeholder="Enter product name"
            required
          />

          <label>Amount</label>
          <input
            type="number"
            value={amount}
            onChange={(event) => setAmount(event.target.value)}
            placeholder="Enter amount"
            min="0.01"
            step="0.01"
            required
          />

          <label>Quantity</label>
          <input
            type="number"
            value={quantity}
            onChange={(event) => setQuantity(event.target.value)}
            min="1"
            max="100"
            required
          />

          <button type="submit" disabled={submitting}>
            {submitting ? "Creating..." : "Create Order"}
          </button>
        </form>
      </section>

      <section className="orders-section">
        <h2>My Orders</h2>

        {orders.length === 0 ? (
          <p className="empty">
            No orders yet. Create your first order!
          </p>
        ) : (
          <div className="order-list">
            {orders.map((order) => (
              <div className="order-card" key={order.id}>
                <h3>{order.product}</h3>
                <p>Order ID: {order.id}</p>
                <p>Amount: ₹{order.amount}</p>
                <p>Quantity: {order.quantity}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default App;
