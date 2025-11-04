import time
from datetime import datetime

import pandas as pd
import plotly.express as px
import psutil
import streamlit as st

# 设置页面配置
st.set_page_config(page_title="LangChain 可视化工具", layout="wide")

# 模拟历史任务数据
history_data = []

# 反馈数据
feedback_data = []

# 性能监控数据
performance_data = {
    "timestamp": [],
    "cpu_usage": [],
    "memory_usage": [],
    "disk_usage": [],
}

# 页面标题
st.title("LangChain 可视化工具")

# 全局日志数据
log_data = []

# 全局调试轨迹数据
debug_trace = []

# 全局工具列表
tools = []


# 日志记录函数
def log_message(message, level="INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_data.append({"时间": timestamp, "级别": level, "消息": message})
    # 限制日志数量
    if len(log_data) > 50:
        log_data.pop(0)


# 调试轨迹记录函数
def log_debug_step(
    step_name, tool_name, input_data, output_data=None, status="running"
):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    debug_step = {
        "时间": timestamp,
        "步骤": step_name,
        "工具": tool_name,
        "输入": input_data,
        "输出": output_data,
        "状态": status,
    }
    debug_trace.append(debug_step)
    # 限制调试轨迹数量
    if len(debug_trace) > 100:
        debug_trace.pop(0)
    return debug_step


# 工具注册函数
def register_tool(name, description, parameters, function):
    tool = {"名称": name, "描述": description, "参数": parameters, "函数": function}
    tools.append(tool)
    log_message(f"工具已注册: {name}")
    return tool


# 模拟一些工具函数
def mock_search_tool(query):
    return f"搜索结果: {query} 的相关信息"


def mock_calculate_tool(expression):
    try:
        result = eval(expression)
        return f"计算结果: {expression} = {result}"
    except:
        return f"计算错误: 无法计算表达式 {expression}"


def mock_translate_tool(text, target_language):
    return f"翻译结果: {text} -> {target_language} 翻译后的文本"


# 注册初始工具
register_tool(
    "搜索工具",
    "用于搜索互联网上的信息",
    [{"名称": "query", "类型": "字符串", "描述": "搜索查询词", "必填": True}],
    mock_search_tool,
)

register_tool(
    "计算工具",
    "用于执行数学计算",
    [{"名称": "expression", "类型": "字符串", "描述": "数学表达式", "必填": True}],
    mock_calculate_tool,
)

register_tool(
    "翻译工具",
    "用于翻译文本到指定语言",
    [
        {"名称": "text", "类型": "字符串", "描述": "要翻译的文本", "必填": True},
        {"名称": "target_language", "类型": "字符串", "描述": "目标语言", "必填": True},
    ],
    mock_translate_tool,
)


# 文档问答相关数据
uploaded_documents = []

# 创建八个标签页
(
    config_tab,
    tool_tab,
    memory_tab,
    support_tab,
    history_tab,
    monitor_tab,
    debug_tab,
    feedback_tab,
    docqa_tab,
) = st.tabs(
    [
        "参数配置",
        "工具配置",
        "记忆管理",
        "智能客服",
        "历史任务",
        "性能监控",
        "调试控制台",
        "反馈查看",
        "文档问答",
    ]
)

# 1. 参数可视化配置面板
with config_tab:
    st.header("参数可视化配置面板")

    # 创建两列布局
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("模型配置")
        model_names = st.multiselect(
            "选择模型",
            [
                "gpt-3.5-turbo",
                "gpt-4",
                "claude-3-opus-20240229",
                "claude-3-sonnet-20240229",
            ],
            default=["gpt-3.5-turbo"],
        )
        temperature = st.slider("温度参数", 0.0, 1.0, 0.7, 0.1)
        max_tokens = st.number_input("最大 tokens", 1, 10000, 2048)

    with col2:
        st.subheader("任务配置")
        task_type = st.selectbox(
            "任务类型", ["文本生成", "代码生成", "摘要生成", "翻译"]
        )
        input_text = st.text_area("输入文本", height=150)

    # 自定义系统提示词和用户身份
    st.subheader("自定义配置")
    system_prompt = st.text_area(
        "系统提示词", height=100, value="你是一个智能助手，帮助用户解决问题。"
    )
    user_identity = st.text_input("用户身份", value="用户")

    # 提交按钮
    if st.button("提交任务"):
        if not model_names:
            st.warning("请至少选择一个模型")
        else:
            # 记录日志
            log_message(
                f"开始执行任务，类型: {task_type}，模型: {', '.join(model_names)}"
            )

            # 记录调试轨迹
            task_step = log_debug_step(
                "任务执行",
                "模型",
                {
                    "任务类型": task_type,
                    "模型名称": model_names,
                    "输入文本": input_text,
                    "温度参数": temperature,
                    "最大 tokens": max_tokens,
                },
            )

            # 模拟任务执行
            with st.spinner("任务执行中..."):
                time.sleep(2)

                # 为每个选择的模型生成结果
                for model_name in model_names:
                    # 记录模型执行步骤
                    model_step = log_debug_step(
                        "模型执行",
                        model_name,
                        {
                            "输入文本": input_text,
                            "温度参数": temperature,
                            "最大 tokens": max_tokens,
                        },
                    )

                    # 生成结果
                    result = f"这是使用 {model_name} 模型生成的结果，温度参数为 {temperature}，最大 tokens 为 {max_tokens}"

                    # 更新模型执行步骤状态
                    model_step["状态"] = "success"
                    model_step["输出"] = result

                    # 保存到历史记录
                    history_data.append(
                        {
                            "任务ID": len(history_data) + 1,
                            "任务类型": task_type,
                            "模型名称": model_name,
                            "输入文本": input_text[:50] + "..."
                            if len(input_text) > 50
                            else input_text,
                            "输出结果": result[:100] + "..."
                            if len(result) > 100
                            else result,
                            "状态": "成功",
                            "开始时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "结束时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "耗时": "2秒",
                        }
                    )

                # 更新任务执行步骤状态
                task_step["状态"] = "success"
                task_step["输出"] = f"共生成 {len(model_names)} 个结果"

                # 记录日志
                log_message(f"任务执行完成，共生成 {len(model_names)} 个结果")

                st.success("任务执行完成！")
                # 显示所有模型的结果
                for i, model_name in enumerate(model_names):
                    st.subheader(f"模型 {i + 1}: {model_name}")
                    result = f"这是使用 {model_name} 模型生成的结果，温度参数为 {temperature}，最大 tokens 为 {max_tokens}"
                    st.write("结果:", result)

                    # 添加反馈功能
                    feedback_key = (
                        f"{len(history_data) - len(model_names) + i + 1}_feedback"
                    )

                    # 点赞按钮
                    if st.button("👍 点赞", key=f"like_{feedback_key}"):
                        # 记录点赞反馈
                        feedback_data.append(
                            {
                                "任务ID": len(history_data) - len(model_names) + i + 1,
                                "模型名称": model_name,
                                "类型": "点赞",
                                "内容": None,
                                "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            }
                        )
                        st.success("感谢您的反馈！")
                        log_message(
                            f"用户点赞了任务 {len(history_data) - len(model_names) + i + 1} 的结果"
                        )
                        # 记录调试轨迹
                        log_debug_step(
                            "反馈操作",
                            "点赞",
                            {
                                "任务ID": len(history_data) - len(model_names) + i + 1,
                                "模型名称": model_name,
                            },
                            status="success",
                        )

                    # 评论输入框
                    comment = st.text_input("添加评论", key=f"comment_{feedback_key}")
                    if st.button("提交评论", key=f"submit_comment_{feedback_key}"):
                        if comment:
                            # 记录评论反馈
                            feedback_data.append(
                                {
                                    "任务ID": len(history_data)
                                    - len(model_names)
                                    + i
                                    + 1,
                                    "模型名称": model_name,
                                    "类型": "评论",
                                    "内容": comment,
                                    "时间": datetime.now().strftime(
                                        "%Y-%m-%d %H:%M:%S"
                                    ),
                                }
                            )
                            st.success("评论提交成功！")
                            log_message(
                                f"用户为任务 {len(history_data) - len(model_names) + i + 1} 的结果添加了评论"
                            )
                            # 记录调试轨迹
                            log_debug_step(
                                "反馈操作",
                                "评论",
                                {
                                    "任务ID": len(history_data)
                                    - len(model_names)
                                    + i
                                    + 1,
                                    "模型名称": model_name,
                                    "评论内容": comment,
                                },
                                status="success",
                            )
                        else:
                            st.warning("评论不能为空")

# 2. 工具管理标签页
with tool_tab:
    st.header("工具管理")

    # 创建三个子标签页
    manage_tab, register_tab, test_tab = st.tabs(
        ["已注册工具", "注册新工具", "测试工具"]
    )

    # 已注册工具列表
    with manage_tab:
        st.subheader("已注册工具列表")

        if tools:
            # 添加工具搜索和分类筛选
            col1, col2 = st.columns(2)
            with col1:
                search_query = st.text_input(
                    "搜索工具", placeholder="输入工具名称或描述"
                )
            with col2:
                # 获取所有工具分类
                categories = list(set(tool.get("分类", "其他") for tool in tools))
                categories.sort()
                selected_category = st.selectbox("按分类筛选", ["全部"] + categories)

            # 筛选工具
            filtered_tools = tools.copy()
            if search_query:
                filtered_tools = [
                    tool
                    for tool in filtered_tools
                    if search_query.lower() in tool["名称"].lower()
                    or search_query.lower() in tool["描述"].lower()
                ]
            if selected_category != "全部":
                filtered_tools = [
                    tool
                    for tool in filtered_tools
                    if tool.get("分类", "其他") == selected_category
                ]

            if filtered_tools:
                for tool in filtered_tools:
                    with st.expander(f"{tool['名称']}", expanded=False):
                        st.markdown(f"**描述:** {tool['描述']}")
                        if "分类" in tool:
                            st.markdown(f"**分类:** {tool['分类']}")
                        st.markdown("**参数:**")
                        params_df = pd.DataFrame(tool["参数"])
                        st.dataframe(
                            params_df, use_container_width=True, hide_index=True
                        )
            else:
                st.info("未找到符合条件的工具")
        else:
            st.info("暂无已注册的工具")

    # 注册新工具
    with register_tab:
        st.subheader("注册新工具")

        with st.form("register_tool_form"):
            tool_name = st.text_input("工具名称")
            tool_description = st.text_area("工具描述")
            tool_category = st.selectbox(
                "工具分类", ["通用工具", "数据处理", "API调用", "其他"]
            )

            # 动态添加参数
            st.markdown("**工具参数:**")
            param_count = st.number_input("参数数量", 1, 10, 1, step=1)

            params = []
            for i in range(param_count):
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    param_name = st.text_input(
                        f"参数{i + 1}名称", key=f"param_name_{i}"
                    )
                with col2:
                    param_type = st.selectbox(
                        f"参数{i + 1}类型",
                        ["字符串", "数字", "布尔值", "列表", "字典"],
                        key=f"param_type_{i}",
                    )
                with col3:
                    param_description = st.text_input(
                        f"参数{i + 1}描述", key=f"param_description_{i}"
                    )
                with col4:
                    param_required = st.checkbox(
                        f"参数{i + 1}必填", key=f"param_required_{i}", value=True
                    )
                with col5:
                    param_default = st.text_input(
                        f"参数{i + 1}默认值", key=f"param_default_{i}"
                    )

                if param_name:
                    params.append(
                        {
                            "名称": param_name,
                            "类型": param_type,
                            "描述": param_description,
                            "必填": param_required,
                            "默认值": param_default if param_default else None,
                        }
                    )

            # 提交按钮
            submitted = st.form_submit_button("注册工具")

            if submitted:
                if not tool_name:
                    st.warning("请输入工具名称")
                elif not tool_description:
                    st.warning("请输入工具描述")
                elif not params:
                    st.warning("请至少添加一个参数")
                else:
                    # 检查工具名称是否已存在
                    if any(tool["名称"] == tool_name for tool in tools):
                        st.warning("工具名称已存在")
                    else:
                        # 这里应该添加实际的工具函数注册逻辑
                        # 目前我们只是模拟一个简单的函数
                        def mock_tool_function(**kwargs):
                            return f"这是{tool_name}的执行结果，参数: {kwargs}"

                        # 注册工具
                        tool = register_tool(
                            tool_name, tool_description, params, mock_tool_function
                        )
                        tool["分类"] = tool_category
                        st.success(f"工具 '{tool_name}' 注册成功！")

    # 测试工具
    with test_tab:
        st.subheader("测试工具")

        if tools:
            # 选择要测试的工具
            selected_tool = st.selectbox("选择工具", [tool["名称"] for tool in tools])

            # 获取选中工具的信息
            tool_info = next(tool for tool in tools if tool["名称"] == selected_tool)

            st.markdown(f"**工具描述:** {tool_info['描述']}")
            if "分类" in tool_info:
                st.markdown(f"**工具分类:** {tool_info['分类']}")

            # 显示工具参数表单
            with st.form("test_tool_form"):
                tool_inputs = {}

                for param in tool_info["参数"]:
                    if param["类型"] == "字符串":
                        tool_inputs[param["名称"]] = st.text_input(
                            param["名称"],
                            help=param["描述"],
                            required=param["必填"],
                            value=param["默认值"] if param["默认值"] else None,
                        )
                    elif param["类型"] == "数字":
                        tool_inputs[param["名称"]] = st.number_input(
                            param["名称"],
                            help=param["描述"],
                            required=param["必填"],
                            value=float(param["默认值"]) if param["默认值"] else None,
                        )
                    elif param["类型"] == "布尔值":
                        tool_inputs[param["名称"]] = st.checkbox(
                            param["名称"],
                            help=param["描述"],
                            value=param["默认值"] == "True"
                            if param["默认值"]
                            else False,
                        )
                    elif param["类型"] == "列表":
                        tool_inputs[param["名称"]] = st.text_area(
                            param["名称"],
                            help=param["描述"],
                            required=param["必填"],
                            value=param["默认值"] if param["默认值"] else "",
                        )
                    elif param["类型"] == "字典":
                        tool_inputs[param["名称"]] = st.text_area(
                            param["名称"],
                            help=param["描述"],
                            required=param["必填"],
                            value=param["默认值"] if param["默认值"] else "{}",
                        )

                # 提交按钮
                submitted = st.form_submit_button("测试工具")

                if submitted:
                    # 处理特殊类型的参数
                    processed_inputs = {}
                    for param in tool_info["参数"]:
                        name = param["名称"]
                        value = tool_inputs[name]

                        if param["类型"] == "列表" and value:
                            # 尝试解析列表
                            try:
                                processed_inputs[name] = eval(value)
                            except:
                                # 如果解析失败，按逗号分隔
                                processed_inputs[name] = [
                                    item.strip() for item in value.split(",")
                                ]
                        elif param["类型"] == "字典" and value:
                            # 尝试解析字典
                            try:
                                processed_inputs[name] = eval(value)
                            except:
                                st.error(f"无法解析参数 {name} 的值为字典，请检查格式")
                                raise
                        else:
                            processed_inputs[name] = value

                    # 记录调试轨迹
                    step = log_debug_step("工具测试", selected_tool, processed_inputs)

                    try:
                        # 执行工具函数
                        result = tool_info["函数"](**processed_inputs)

                        # 更新调试轨迹状态
                        step["状态"] = "success"
                        step["输出"] = result

                        st.success("工具执行成功！")
                        st.code(result)
                    except Exception as e:
                        # 更新调试轨迹状态
                        step["状态"] = "error"
                        step["输出"] = str(e)

                        st.error(f"工具执行失败: {e}")
        else:
            st.info("暂无已注册的工具可测试")

# 3. 记忆管理标签页
with memory_tab:
    st.header("记忆管理")

    # 记忆存储策略选择
    st.subheader("记忆存储策略")
    memory_strategy = st.selectbox(
        "选择记忆存储策略", ["短期记忆", "长期记忆", "混合记忆"]
    )

    # 记忆数据详情
    st.subheader("记忆数据详情")

    # 模拟记忆数据
    memory_data = [
        {
            "会话ID": "session_001",
            "创建时间": "2024-03-15 10:30:00",
            "记忆条目数": 15,
            "大小": "2.3KB",
        },
        {
            "会话ID": "session_002",
            "创建时间": "2024-03-15 11:15:00",
            "记忆条目数": 8,
            "大小": "1.2KB",
        },
        {
            "会话ID": "session_003",
            "创建时间": "2024-03-15 14:45:00",
            "记忆条目数": 22,
            "大小": "3.1KB",
        },
    ]

    df_memory = pd.DataFrame(memory_data)
    st.dataframe(df_memory, use_container_width=True, hide_index=True)

    # 会话切换
    st.subheader("切换会话")
    selected_session = st.selectbox("选择会话", df_memory["会话ID"])

    if st.button("切换到所选会话"):
        log_message(f"切换到会话: {selected_session}")
        # 记录调试轨迹
        log_debug_step(
            "记忆管理", "会话切换", {"当前会话": selected_session}, status="success"
        )
        st.success(f"已切换到会话: {selected_session}")

    # 记忆清理
    st.subheader("记忆清理")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("清理当前会话记忆"):
            log_message("清理当前会话记忆")
            # 记录调试轨迹
            log_debug_step(
                "记忆管理", "记忆清理", {"清理类型": "当前会话"}, status="success"
            )
            st.warning("当前会话记忆已清理")
    with col2:
        if st.button("清理所有会话记忆", type="primary"):
            log_message("清理所有会话记忆")
            # 记录调试轨迹
            log_debug_step(
                "记忆管理", "记忆清理", {"清理类型": "所有会话"}, status="success"
            )
            st.warning("所有会话记忆已清理")

# 4. 智能客服标签页
with support_tab:
    st.header("智能客服")

    # 模型选择
    st.subheader("模型选择")
    chat_model_names = st.multiselect(
        "选择回复模型",
        [
            "gpt-3.5-turbo",
            "gpt-4",
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
        ],
        default=["gpt-3.5-turbo"],
    )

    # 聊天界面
    chat_container = st.container()

    # 输入框
    user_input = st.text_input("请输入您的问题...")

    if user_input:
        if not chat_model_names:
            st.warning("请至少选择一个模型")
        else:
            with chat_container:
                # 显示用户输入
                st.markdown(f"**{user_identity}**: {user_input}")
                log_message(f"用户提问: {user_input}")

                # 记录调试轨迹
                chat_step = log_debug_step(
                    "智能客服",
                    "模型",
                    {
                        "用户身份": user_identity,
                        "用户提问": user_input,
                        "模型名称": chat_model_names,
                        "系统提示词": system_prompt,
                    },
                )

                # 为每个选择的模型生成回复
                for i, model_name in enumerate(chat_model_names):
                    # 记录模型执行步骤
                    model_step = log_debug_step(
                        "模型回复",
                        model_name,
                        {"用户提问": user_input, "系统提示词": system_prompt},
                    )

                    # 模拟AI回复
                    with st.spinner(f"{model_name} 正在思考..."):
                        time.sleep(1)

                        # 这里应该添加实际的AI回复生成代码，使用自定义的系统提示词
                        ai_response = f"这是 {model_name} 生成的回复示例。根据系统提示词：'{system_prompt}'，您的问题是：{user_input}"

                        # 更新模型执行步骤状态
                        model_step["状态"] = "success"
                        model_step["输出"] = ai_response

                        st.markdown(f"**{model_name}**: {ai_response}")
                        log_message(f"{model_name} 回复: {ai_response}")

                        # 添加反馈功能
                        # 生成唯一的key
                        feedback_key = f"chat_{len(history_data) + i + 1}_feedback"

                        # 点赞按钮
                        if st.button("👍 点赞", key=f"like_{feedback_key}"):
                            # 记录点赞反馈
                            feedback_data.append(
                                {
                                    "任务ID": len(history_data) + i + 1,
                                    "模型名称": model_name,
                                    "类型": "点赞",
                                    "内容": None,
                                    "时间": datetime.now().strftime(
                                        "%Y-%m-%d %H:%M:%S"
                                    ),
                                }
                            )
                            st.success("感谢您的反馈！")
                            log_message(f"用户点赞了 {model_name} 的回复")
                            # 记录调试轨迹
                            log_debug_step(
                                "反馈操作",
                                "点赞",
                                {
                                    "任务ID": len(history_data) + i + 1,
                                    "模型名称": model_name,
                                },
                                status="success",
                            )

                        # 评论输入框
                        comment = st.text_input(
                            "添加评论", key=f"comment_{feedback_key}"
                        )
                        if st.button("提交评论", key=f"submit_comment_{feedback_key}"):
                            if comment:
                                # 记录评论反馈
                                feedback_data.append(
                                    {
                                        "任务ID": len(history_data) + i + 1,
                                        "模型名称": model_name,
                                        "类型": "评论",
                                        "内容": comment,
                                        "时间": datetime.now().strftime(
                                            "%Y-%m-%d %H:%M:%S"
                                        ),
                                    }
                                )
                                st.success("评论提交成功！")
                                log_message(f"用户为 {model_name} 的回复添加了评论")
                                # 记录调试轨迹
                                log_debug_step(
                                    "反馈操作",
                                    "评论",
                                    {
                                        "任务ID": len(history_data) + i + 1,
                                        "模型名称": model_name,
                                        "评论内容": comment,
                                    },
                                    status="success",
                                )
                            else:
                                st.warning("评论不能为空")

                # 更新智能客服步骤状态
                chat_step["状态"] = "success"
                chat_step["输出"] = f"共生成 {len(chat_model_names)} 个回复"

# 5. 历史推理任务记录表格
with history_tab:
    st.header("历史推理任务记录")

    if history_data:
        # 创建表格
        df = pd.DataFrame(history_data)

        # 添加筛选器
        st.subheader("筛选任务")
        filter_type = st.selectbox(
            "按任务类型筛选", ["全部"] + list(df["任务类型"].unique())
        )
        filter_model = st.selectbox(
            "按模型筛选", ["全部"] + list(df["模型名称"].unique())
        )

        # 应用筛选
        filtered_df = df.copy()
        if filter_type != "全部":
            filtered_df = filtered_df[filtered_df["任务类型"] == filter_type]
        if filter_model != "全部":
            filtered_df = filtered_df[filtered_df["模型名称"] == filter_model]

        # 显示表格
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

        # 添加统计信息
        st.subheader("任务统计")
        col1, col2, col3 = st.columns(3)
        col1.metric("总任务数", len(df))
        col2.metric("成功任务数", len(df[df["状态"] == "成功"]))
        col3.metric("失败任务数", len(df[df["状态"] == "失败"]))
    else:
        st.info("暂无任务记录")

# 6. 电脑性能监控仪表盘
with monitor_tab:
    st.header("电脑性能监控仪表盘")

    # 创建三列布局
    col1, col2, col3 = st.columns(3)

    # 实时性能指标
    with col1:
        st.subheader("CPU 使用率")
        cpu_placeholder = st.empty()

    with col2:
        st.subheader("内存使用率")
        memory_placeholder = st.empty()

    with col3:
        st.subheader("磁盘使用率")
        disk_placeholder = st.empty()

    # 性能趋势图
    st.subheader("性能趋势")
    chart_placeholder = st.empty()

    # 实时更新性能数据
    def update_performance():
        # 获取当前性能数据
        timestamp = datetime.now().strftime("%H:%M:%S")
        cpu_usage = psutil.cpu_percent(interval=0.1)
        memory_usage = psutil.virtual_memory().percent
        disk_usage = psutil.disk_usage("C:").percent

        # 更新性能数据列表
        performance_data["timestamp"].append(timestamp)
        performance_data["cpu_usage"].append(cpu_usage)
        performance_data["memory_usage"].append(memory_usage)
        performance_data["disk_usage"].append(disk_usage)

        # 限制数据长度，只保留最近20个点
        if len(performance_data["timestamp"]) > 20:
            for key in performance_data:
                performance_data[key] = performance_data[key][-20:]

        # 更新指标卡片
        cpu_placeholder.metric("当前使用率", f"{cpu_usage:.1f}%")
        memory_placeholder.metric("当前使用率", f"{memory_usage:.1f}%")
        disk_placeholder.metric("当前使用率", f"{disk_usage:.1f}%")

        # 更新趋势图
        df = pd.DataFrame(performance_data)
        fig = px.line(
            df,
            x="timestamp",
            y=["cpu_usage", "memory_usage", "disk_usage"],
            labels={"value": "使用率 (%)", "timestamp": "时间"},
            title="性能趋势 (最近20秒)",
        )
        chart_placeholder.plotly_chart(fig, use_container_width=True)

    # 使用Streamlit的定时器更新性能数据
    while True:
        update_performance()
        time.sleep(1)

# 7. 调试控制台标签页
with debug_tab:
    st.header("应用调试控制台")

    # 创建两个子标签页
    log_tab, trace_tab = st.tabs(["日志信息", "实时调试轨迹"])

    # 日志信息子标签页
    with log_tab:
        st.subheader("日志信息")

        # 日志级别筛选
        log_levels = st.multiselect(
            "筛选日志级别", ["ALL", "INFO", "WARNING", "ERROR"], default=["ALL"]
        )

        # 显示日志
        if log_data:
            # 应用筛选
            filtered_logs = log_data.copy()
            if "ALL" not in log_levels:
                filtered_logs = [
                    log for log in filtered_logs if log["级别"] in log_levels
                ]

            # 按时间倒序排列
            filtered_logs.reverse()

            # 显示日志
            for log in filtered_logs:
                if log["级别"] == "ERROR":
                    st.error(f"{log['时间']} [{log['级别']}]: {log['消息']}")
                elif log["级别"] == "WARNING":
                    st.warning(f"{log['时间']} [{log['级别']}]: {log['消息']}")
                else:
                    st.info(f"{log['时间']} [{log['级别']}]: {log['消息']}")
        else:
            st.info("暂无日志信息")

    # 实时调试轨迹子标签页
    with trace_tab:
        st.subheader("实时调试轨迹")

        # 清空调试轨迹按钮
        if st.button("清空调试轨迹"):
            debug_trace.clear()
            st.success("调试轨迹已清空")

        # 显示调试轨迹
        if debug_trace:
            # 按时间顺序排列
            sorted_trace = sorted(debug_trace, key=lambda x: x["时间"])

            # 添加筛选功能
            col1, col2 = st.columns(2)
            with col1:
                # 按步骤筛选
                steps = list(set(step["步骤"] for step in sorted_trace))
                steps.sort()
                selected_step = st.selectbox("按步骤筛选", ["全部"] + steps)
            with col2:
                # 按状态筛选
                statuses = list(set(step["状态"] for step in sorted_trace))
                statuses.sort()
                selected_status = st.selectbox("按状态筛选", ["全部"] + statuses)

            # 筛选调试轨迹
            filtered_trace = sorted_trace.copy()
            if selected_step != "全部":
                filtered_trace = [
                    step for step in filtered_trace if step["步骤"] == selected_step
                ]
            if selected_status != "全部":
                filtered_trace = [
                    step for step in filtered_trace if step["状态"] == selected_status
                ]

            if filtered_trace:
                # 创建一个容器来显示调试轨迹
                trace_container = st.container()

                with trace_container:
                    for step in filtered_trace:
                        # 使用不同的颜色显示不同的状态
                        if step["状态"] == "success":
                            status_color = "#4CAF50"
                        elif step["状态"] == "error":
                            status_color = "#F44336"
                        else:
                            status_color = "#2196F3"

                        # 创建一个可展开的区域来显示步骤详情
                        with st.expander(
                            f"{step['时间']} - {step['步骤']} ({step['工具']})",
                            expanded=True,
                        ):
                            st.markdown(
                                f"<div style='color: {status_color}; font-weight: bold;'>状态: {step['状态'].capitalize()}</div>",
                                unsafe_allow_html=True,
                            )
                            st.markdown("**输入:**")
                            if isinstance(step["输入"], dict):
                                st.json(step["输入"])
                            else:
                                st.code(step["输入"])

                            if step["输出"] is not None:
                                st.markdown("**输出:**")
                                if isinstance(step["输出"], dict):
                                    st.json(step["输出"])
                                else:
                                    st.code(step["输出"])
            else:
                st.info("未找到符合条件的调试轨迹")
        else:
            st.info("暂无调试轨迹")

# 8. 反馈查看标签页
with feedback_tab:
    st.header("反馈查看")

    if feedback_data:
        # 创建反馈数据表格
        df_feedback = pd.DataFrame(feedback_data)

        # 添加筛选器
        st.subheader("筛选反馈")
        filter_model = st.selectbox(
            "按模型筛选", ["全部"] + list(df_feedback["模型名称"].unique())
        )
        filter_type = st.selectbox(
            "按反馈类型筛选", ["全部"] + list(df_feedback["类型"].unique())
        )

        # 应用筛选
        filtered_feedback = df_feedback.copy()
        if filter_model != "全部":
            filtered_feedback = filtered_feedback[
                filtered_feedback["模型名称"] == filter_model
            ]
        if filter_type != "全部":
            filtered_feedback = filtered_feedback[
                filtered_feedback["类型"] == filter_type
            ]

        # 显示表格
        st.dataframe(filtered_feedback, use_container_width=True, hide_index=True)

        # 添加统计信息
        st.subheader("反馈统计")
        col1, col2, col3 = st.columns(3)
        col1.metric("总反馈数", len(df_feedback))
        col2.metric("点赞数", len(df_feedback[df_feedback["类型"] == "点赞"]))
        col3.metric("评论数", len(df_feedback[df_feedback["类型"] == "评论"]))
    else:
        st.info("暂无反馈数据")

# 9. 文档问答标签页
with docqa_tab:
    st.header("文档问答")

    # 上传文档区域
    st.subheader("上传文档")
    uploaded_files = st.file_uploader(
        "选择要上传的文档", accept_multiple_files=True, type=["pdf", "txt", "docx"]
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            # 检查文件是否已上传
            if uploaded_file.name not in [doc["名称"] for doc in uploaded_documents]:
                # 读取文件内容
                file_content = uploaded_file.read()

                # 存储文档信息
                uploaded_documents.append(
                    {
                        "名称": uploaded_file.name,
                        "类型": uploaded_file.type,
                        "大小": uploaded_file.size,
                        "内容": file_content,
                    }
                )

                log_message(f"文档上传成功: {uploaded_file.name}")
                # 记录调试轨迹
                log_debug_step(
                    "文档问答",
                    "文档上传",
                    {
                        "文档名称": uploaded_file.name,
                        "文档类型": uploaded_file.type,
                        "文档大小": uploaded_file.size,
                    },
                    status="success",
                )

    # 显示已上传文档列表
    if uploaded_documents:
        st.subheader("已上传文档")

        # 选择要问答的文档
        selected_doc = st.selectbox(
            "选择文档", [doc["名称"] for doc in uploaded_documents]
        )

        # 显示文档内容预览
        st.subheader("文档内容预览")
        for doc in uploaded_documents:
            if doc["名称"] == selected_doc:
                # 根据文件类型显示不同的预览方式
                if doc["类型"] == "text/plain":
                    st.text_area("内容", doc["内容"].decode("utf-8"), height=200)
                else:
                    st.info(
                        f"文档类型 {doc['类型']} 暂不支持预览，请使用文本编辑器查看。"
                    )

        # 问答区域
        st.subheader("问答区域")

        # 输入问题
        question = st.text_input("请输入您的问题")

        if question:
            log_message(f"用户对文档 '{selected_doc}' 提问: {question}")

            # 记录调试轨迹
            docqa_step = log_debug_step(
                "文档问答",
                "文档分析工具",
                {"文档名称": selected_doc, "用户提问": question},
            )

            # 模拟文档问答过程
            with st.spinner("正在分析文档并生成答案..."):
                time.sleep(2)

                # 这里应该添加实际的文档问答代码
                answer = (
                    f"这是对文档 '{selected_doc}' 中关于 '{question}' 问题的回答示例。"
                )

                # 更新文档问答步骤状态
                docqa_step["状态"] = "success"
                docqa_step["输出"] = answer

                st.success("答案已生成")
                st.write("问题:", question)
                st.write("答案:", answer)

                log_message(f"文档问答答案生成成功: {selected_doc}")
    else:
        st.info("请先上传文档")
