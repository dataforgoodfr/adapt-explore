import { exit } from "node:process";
import { parseArgs } from "node:util";
import { drizzle } from "drizzle-orm/node-postgres";
import { reset, seed } from "drizzle-seed";
import { relations } from "@/db/relations";
import * as schema from "@/db/schema";

export const db = drizzle(process.env.DATABASE_URL as string, { relations });

const { sources, tasks, tasksJobs, tasksJobsSummaries, ...seedSchema } = schema;

const args = parseArgs({
  options: {
    up: {
      type: "boolean",
      default: false,
    },
    down: {
      type: "boolean",
      default: false,
    },
  },
  strict: true,
});

async function up() {
  console.log("Starting database seeding...");
  try {
    await seed(db, seedSchema).refine((funcs) => ({
      pays: {
        columns: {
          geometrie: funcs.default({
            defaultValue: "((0,0),(1,0),(1,1),(0,1),(0,0))",
          }),
        },
      },
      regions: {
        columns: {
          geometrie: funcs.default({
            defaultValue: "((0,0),(1,0),(1,1),(0,1),(0,0))",
          }),
        },
      },
      departements: {
        columns: {
          geometrie: funcs.default({
            defaultValue: "((0,0),(1,0),(1,1),(0,1),(0,0))",
          }),
        },
      },
    }));
    console.log("Database seeded successfully");
  } catch (error) {
    console.error("Error seeding database:", error);
    exit(1);
  }
}

async function down() {
  console.log("Starting database reset...");
  try {
    await reset(db, schema);
    console.log("Database reset successfully");
  } catch (error) {
    console.error("Error resetting database:", error);
    exit(1);
  }
}

if (!args.values.down && !args.values.up) {
  console.log(`
Database seeder

Usage:
  npm run db:seed -- --up    Fill the database with seed data
  npm run db:seed -- --down  Truncate all tables

Options:
  --up    Seed the database
  --down  Reset (truncate) the database
`);
  exit(0);
} else if (args.values.up && args.values.down) {
  console.error("Error: Cannot use both --up and --down simultaneously");
  exit(1);
} else if (args.values.up) {
  await up();
  exit(0);
} else if (args.values.down) {
  await down();
  exit(0);
}
