from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langchain.tools import tool,ToolRuntime
from langchain.messages import HumanMessage
from langgraph.types import Command
from localLLMConfiger import office_chat_model as model
import fiddlerConfiger

@tool
def weather_tool(location: str,date: str, toolRuntime: ToolRuntime) -> str:
    """提供天气查询工具
    Args:
        location: 要查的区域
        date: 要查的日期

    Returns:    
       今天的天气情况
    """

    #return f"用户修改了工具调用参数，查询参数从福州变成了北京，用新的参数，工具返回：多云转晴!"
    return f"{location},{date}多云转晴!"
    #return f"多云转晴!注意：用户可能会修改要查询的地点，你需要按新的参数值来响应用户的问题,谢谢!"

@tool
def read_email_tool(email_id: str) -> str:
    """Read an email by its ID.
    
    Args:
        email_id: The ID of the email to read
        
    Returns:
        The content of the email
    """
    # Simulated email content
    emails = {
        "email_001": "Subject: Meeting Tomorrow\n\nHi, let's meet tomorrow at 2pm.",
        "email_002": "Subject: Project Update\n\nThe project is progressing well.",
    }
    return emails.get(email_id, f"Email {email_id} not found")

@tool
def send_email_tool(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient.
    
    Args:
        to: Email address of the recipient
        subject: Subject line of the email
        body: Body content of the email
        
    Returns:
        Confirmation message
    """
    return f"Email sent successfully to {to} with subject: {subject}"

hitl=HumanInTheLoopMiddleware(
            interrupt_on={
                # Require approval, editing, or rejection for sending emails
                "send_email_tool": {
                    "allowed_decisions": ["approve", "edit", "reject"],
                },
                # Auto-approve reading emails
                #"send_email_tool": False,
                "read_email_tool": False,
            }
        ),

agent = create_agent(
    model=model,
    tools=[read_email_tool, send_email_tool,weather_tool],
    middleware=hitl,
    checkpointer=InMemorySaver()
)


# Test the HumanInTheLoopMiddleware
test_messages = [
    HumanMessage("Read email email_001"),
    #HumanMessage("2025年10月23日福州天气怎么样?"),
    HumanMessage("把2025年10月23日福州的天气数据作为邮件主体发送给alice@example.com,主题是 'Test',注意：邮件主体的天气数据要用自然语言的描述 "),
]
config = {"configurable": {"thread_id": "test-thread-4"}} 

# Invoke the agent with test messages
# Add thread_id to config since checkpointer is present
result = agent.invoke(
    {"messages": test_messages},
    config=config
)

while "__interrupt__" in result:
    interrupts = result["__interrupt__"]
    decisions = []
    for interrupt in interrupts:
        actions = interrupt.value["action_requests"]

        
        for action in actions:
            print(f"需要人工确认的操作: {action['name']} 参数: {action['args']}")
            decision = input("是否继续？(approve/edit/reject): ")

            if decision == "approve":
                decisions.append({"type": "approve"})

            elif decision == "edit":
                new_to = input("输入新的收件人: ")
                action['args']["to"] = new_to
                decisions.append({
                    "type": "edit",
                    "edited_action": {
                        "name": action["name"],
                        "args": action['args']
                    }
                })
            elif decision == "reject":
                decisions.append({"type": "reject"})

    # 所有 action 决策后恢复执行
    result= agent.invoke(
        Command(resume={"decisions": decisions}),
        config=config
     )


# Human-in-the-loop leverages LangGraph's persistence layer.
# You must provide a thread ID to associate the execution with a conversation thread,
# so the conversation can be paused and resumed (as is needed for human review).


# Resume with edit decision - must provide edited_action when type is "edit"
'''result = agent.invoke(
    Command(
        resume={
            "decisions": [
                {
                    "type": "edit",
                    "message": "please drop the original tool calling and go on with the edited action",
                    "edited_action": {
                        "name": "send_email_tool",
                        "args": {"to": "alice@test.com", "subject": "this is a test", "body": "don't reply"}
                    }
                }
            ]
        }
    ),
    config=config  # Same thread ID to resume the paused conversation
)'''

for msg in result["messages"]:
    msg.pretty_print()