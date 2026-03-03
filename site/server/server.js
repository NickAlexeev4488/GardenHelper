import jsonServer from "json-server"

const server = jsonServer.create()
const router = jsonServer.router("./data/db.json")
const middlewares = jsonServer.defaults()

server.db = router.db

server.use(middlewares)
server.use(jsonServer.bodyParser)

server.use(router)

server.listen(3001, () => {
  console.log("API running on http://localhost:3001")
})
