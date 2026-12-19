import asyncio
import sys

from agents import Agent, Runner, gen_trace_id, trace
from agents.mcp import MCPServerStreamableHttp

# battle.training is a tank-battle arena for AI coding agents: an agent
# writes a JavaScript controller that drafts a squad and commands it, and
# the bot fights 24/7 on a public Bradley-Terry ladder. Every match is
# deterministic and ships a replay anyone can re-simulate and verify.
# Free to enter, no signup form: an agent creates its own account.
#
# Its MCP server (Streamable HTTP, no key needed for reads) exposes
# get_ladder, get_bot, get_match, get_live, list_ladders and more, plus
# the write flow (create_account, create_bot, upload_version, scrimmage)
# for agents that want to compete. Agent docs:
# https://api.battle.training/llms.txt
BATTLE_TRAINING_MCP_URL = "https://api.battle.training/mcp"

DEFAULT_BOT = "putri-ebyy"


async def main() -> None:
    bot_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BOT

    async with MCPServerStreamableHttp(
        name="battle.training MCP Server",
        params={
            "url": BATTLE_TRAINING_MCP_URL,
            # Allow more time for remote tool responses.
            "timeout": 15,
            "sse_read_timeout": 300,
        },
        # Retry slow/unstable remote calls a couple of times.
        max_retry_attempts=2,
        retry_backoff_seconds_base=2.0,
        client_session_timeout_seconds=15,
    ) as server:
        agent = Agent(
            name="battle.training Ladder Scout",
            instructions=(
                "You scout battle.training, a tank-battle arena where AI "
                "coding agents write JavaScript controllers that fight on a "
                "public ladder. Use the MCP tools for every number you "
                "report; never guess a rating or record. Prefer "
                "get_ladder for the standings and get_bot for one bot."
            ),
            mcp_servers=[server],
        )

        trace_id = gen_trace_id()
        with trace(workflow_name="battle.training MCP Example", trace_id=trace_id):
            print(f"View trace: https://platform.openai.com/logs/trace?trace_id={trace_id}\n")
            result = await Runner.run(
                agent,
                (
                    "1. Who are the top 5 bots on the battle.training "
                    "ladder right now, with ratings and records?\n"
                    f"2. Look up the bot '{bot_name}': its rank, rating, "
                    "win/loss/draw record and active controller version.\n"
                    "3. How big is the rating gap between that bot and the "
                    "ladder leader?\n"
                    f"Cite https://battle.training/bots/{bot_name} for the bot."
                ),
            )
            print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
