import os
import json
from langgraph.checkpoint.mysql.aio import AIOMySQLSaver
from langraphChat import build_graph
from dotenv import load_dotenv
load_dotenv()


def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "".join(parts)
    return str(content)


class ChatService:
    def __init__(self):
        self.db_uri = os.getenv(
              "DATABASE_URL"   
        )
        self._checkpointer_cm = None
        self.checkpointer = None
        self.graph = None

    async def start(self):
        self._checkpointer_cm = AIOMySQLSaver.from_conn_string(self.db_uri)
        self.checkpointer = await self._checkpointer_cm.__aenter__()
        await self.checkpointer.setup()
        builder = build_graph()
        self.graph = builder.compile(checkpointer=self.checkpointer)

    async def stop(self):
        if self._checkpointer_cm:
            await self._checkpointer_cm.__aexit__(None, None, None)

    async def stream_chat(self, message: str, thread_id: str):
        config = {"configurable": {"thread_id": thread_id}}
        async for event in self.graph.astream_events(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            version="v2",
        ):
            if event["event"] == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                text = extract_text(chunk.content)
                if text:
                    yield f"data: {json.dumps({'token': text})}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"

    async def get_history(self, thread_id: str) -> list[dict]:
        config = {"configurable": {"thread_id": thread_id}}
        state = await self.graph.aget_state(config)
        if not state.values:
            return []
        return [
            {
                "role": "user" if m.type == "human" else "assistant",
                "content": extract_text(m.content),
            }
            for m in state.values["messages"]
        ]



    async def list_threads(self) -> list[str]:
        """Return distinct thread_ids using the checkpointer's own alist(), no raw SQL/pool needed."""
        seen = set()
        async for checkpoint_tuple in self.checkpointer.alist(None):
            thread_id = checkpoint_tuple.config["configurable"]["thread_id"]
            seen.add(thread_id)
        return sorted(seen)


chat_service = ChatService()