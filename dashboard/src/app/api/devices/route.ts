import { connection } from "next/server"
import { getSource } from "@/lib/data"


export async function GET() {
  await connection()
  return Response.json(await (await getSource()).devices())
}
