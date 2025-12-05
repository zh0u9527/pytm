# encoding=utf-8

from pytm.pytm import Assumption
# springboot 技术栈
springboot = [
    Assumption(
            "服务器未使用php代码",
            exclude=["INP16"],
        ),
    Assumption(
        name='编程语言为高级语言，会自动管理内存',
        exclude=['INP24']
    )
]