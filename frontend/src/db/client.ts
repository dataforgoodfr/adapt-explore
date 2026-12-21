import "server-only";
import { drizzle } from "drizzle-orm/node-postgres";
import { relations } from "@/db/relations";

export const db = drizzle(process.env.DATABASE_URL as string, { relations });
