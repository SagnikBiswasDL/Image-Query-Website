import { useState } from "react"

export default function App() {

  const [msg, setMsg] = useState("Click the button.")

  async function ping() {
    setMsg("Loading")
    const res = await fetch("http://127.0.0.1:8000/health")
    const data = await res.json()
    setMsg(JSON.stringify(data))
  }

  return (
    <div style = {{ padding : 24, fontFamily: "system-ui" }} >
      <h1>Full Stack Image Query</h1>
      <button onClick={ping}>Ping backend</button>
      <p>{msg}</p>
    </div>
  )
}