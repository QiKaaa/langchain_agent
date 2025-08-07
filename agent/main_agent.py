# main_agent.py
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from config.prompts import AGENT_PROMPT
from tools import register_tools  # 从工具模块导入注册函数

class AgentManager:
    def __init__(self, api_keys, tool_categories=["default"]):
        self.api_keys = api_keys
        self.tool_categories = tool_categories
        self.llm = self._init_llm()
        self.tools = register_tools(tool_categories)
        self.agent_executor = self._create_agent()
        
    def _init_llm(self):
        return ChatOpenAI(
            model="deepseek-chat",
            api_key=self.api_keys["DEEPSEEK"],
            base_url="https://api.deepseek.com/v1",
            temperature=0.3
        )
    
    def _create_agent(self):
        # 创建带工具的代理
        agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=AGENT_PROMPT
        )
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5,
            return_intermediate_steps=False
        )
    
    def run_agent(self, user_query):
        response = self.agent_executor.invoke({"input": user_query})
        
        # 提取工具使用历史
        tool_history = []
        
        # 检查中间步骤是否存在
        if "intermediate_steps" in response and response["intermediate_steps"]:
            for step in response["intermediate_steps"]:
                if len(step) >= 1:
                    action = step[0]
                    # 兼容不同版本的LangChain工具调用结构
                    if hasattr(action, 'tool'):
                        tool_name = action.tool
                    elif hasattr(action, 'tool_name'):
                        tool_name = action.tool_name
                    else:
                        tool_name = str(type(action).__name__)
                    
                    # 获取工具输入
                    if hasattr(action, 'tool_input'):
                        tool_input = action.tool_input
                    elif hasattr(action, 'args'):
                        tool_input = str(action.args)
                    else:
                        tool_input = "未知输入"
                    
                    tool_history.append(f"{tool_name}({tool_input})")
        
        return {
            "output": response["output"],
            "used_tools": " → ".join(tool_history) if tool_history else "无工具使用"
        }
