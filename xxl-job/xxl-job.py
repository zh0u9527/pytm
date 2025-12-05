# encoding: utf-8
"""
# Actor 用户
# xxl-job admin 管理后台
# xxl-job executor  任务调度
# database 存储数据
"""
from pytm.pytm import *

https = 'HTTPS'
http = 'HTTP'
mysql_protocol = 'MySQL'

tm = TM("xxl-job tm")
tm.description = "xxl-job tm"
tm.isOrdered = True
tm.mergeResponses = True

# boundaries
user_bound = Boundary('user')
db_bound = Boundary('database')
manage_ui_bound = Boundary('manage_ui')
executor_bound = Boundary('executor')

# entities
user = Actor('用户')
mysql = Datastore('数据库')
manage_ui_ser = Server('web管理系统')
user_info_process = Process('用户管理模块')  # 用户密码、角色、权限等
executor_ser = Server('任务调度器')

# entities config
mysql.inBoundary =  db_bound
mysql.storesPII = False
mysql.storesLogData = True
mysql.type = DatastoreType.SQL
mysql.hasWriteAccess = True
mysql.port = 3306
mysql.protocol = mysql_protocol
mysql.levels = [2]
mysql.inScope = False   # 系统采用站库分离，且数据库与前端用户是隔离的，排除威胁分析
mysql.controls.isHardened = True    # 加固处理

manage_ui_ser.inBoundary = manage_ui_bound
manage_ui_ser.usesSessionTokens = True
manage_ui_ser.protocol = https
manage_ui_ser.port = 443
manage_ui_ser.handlesResources = True
manage_ui_ser.OS = 'centos'
manage_ui_ser.controls.isHardened = True
manage_ui_ser.controls.authorizesSource = True
manage_ui_ser.controls.disablesDTD = True
manage_ui_ser.levels = [2]
manage_ui_ser.controls.encodesOutput = True     # 编码输出，防xss，针对富文本组件启用过滤器
manage_ui_ser.controls.sanitizesInput = True    # 富文本组件xss过滤

user_info_process.codeType = 'Managed'
user_info_process.environment = '调度器代码执行的环境，这里支持Java、python、shell等语言'
user_info_process.inBoundary = manage_ui_bound

executor_ser.inBoundary = executor_bound
executor_ser.port = 80
executor_ser.protocol = http
executor_ser.Os = 'centos'
executor_ser.controls.authorizesSource = True
executor_ser.controls.isHardened = True
executor_ser.levels = [2]

user.inBoundary = user_bound
user.levels = [2]

# dataflows
# user to manage_ui
user_to_web = Dataflow(user, manage_ui_ser,'用户访问web服务器')
user_to_web.dstPort = 443
user_to_web.protocol = https
user_to_web.usesSessionTokens = True

# ui to executor
ui_to_executor = Dataflow(manage_ui_ser, executor_ser,'web服务器调用任务调度器')
ui_to_executor.dstPort = 80
ui_to_executor.protocol = http
ui_to_executor.severity = 5    # 请求数据涉及脚本
ui_to_executor.usesSessionTokens = True

executor_to_ui = Dataflow(executor_ser, manage_ui_ser ,'任务调度器返回任务执行结果')
executor_to_ui.srcPort = 80
executor_to_ui.protocol = http
executor_to_ui.responseTo = ui_to_executor

# ui to user_info_process
ui_to_user_info_process = Dataflow(manage_ui_ser, user_info_process ,'操作用户管理模块')
user_info_process_to_ui = Dataflow(user_info_process, manage_ui_ser ,'返回操作结果')
user_info_process_to_ui.responseTo = ui_to_user_info_process

# ui to db
ui_to_db = Dataflow(manage_ui_ser, mysql ,'web系统保存信息')
ui_to_db.protocol = mysql_protocol
ui_to_db.dstPort = 3306
ui_to_db.severity = 5  # 包含密码信息

db_to_ui = Dataflow(mysql, manage_ui_ser,'返回web系统操作信息')
db_to_ui.protocol = mysql_protocol
db_to_ui.responseTo = ui_to_db

web_to_user = Dataflow(manage_ui_ser, user ,'返回用户的操作结果')
web_to_user.protocol = https
web_to_user.responseTo = user_to_web

# data
user_to_web.data = [
    Data(
        name = '用户访问系统',
        classification = Classification.SENSITIVE,
        description = '用户对web系统的CRUD操作',
    ),
    Data(
        name = '用户身份凭据',
        description = "用户的身份凭据",
        classification = Classification.TOP_SECRET,
        traverses = [user_to_web, ui_to_db, ui_to_executor]
    )
]
web_to_user.data = [Data(
    name = '系统返回用户的操作结果',
    classification = Classification.SENSITIVE
)]
ui_to_executor.data = [Data(
    name = '管理员用户调用执行器',
    description = '该操作仅限管理员进行操作，其中涉及到脚本内容，能够在系统上执行代码',
    classification = Classification.TOP_SECRET
)]
executor_to_ui.data = [Data(
    name = '执行器返回执行结果',
    classification = Classification.SENSITIVE,
    description = '执行器返回任务执行结果，其中可能包含一些敏感数据'
)]
ui_to_user_info_process.data = [
    Data(
        name = '用户修改自身用户信息',
        description = '普通用户可以调用该流程修改自身的用户信息，比如用户名、密码、性别等信息',
        classification = Classification.TOP_SECRET
    ),
    Data(
        name = '管理员用户修改系统用户信息',
        description = '管理员能够修改系统所有的用户信息，其中包括用户的密码、权限等敏感操作',
        classification = Classification.TOP_SECRET
    )
]
user_info_process_to_ui = [
    Data(
        name = '返回用户/管理员修改用户信息之后的结果',
        classification = Classification.SENSITIVE
    )
]
ui_to_db.data = [Data(
    name= '保存用户操作数据',
    description = '将用户的操作信息保存到数据库中，包含业务数据和操作日志',
    classification = Classification.SECRET
)]
db_to_ui.data = [Data(
    name = '返回用户操作数据',
    description = '数据库响应用户新增、查询等操作的数据及操作信息',
    classification = Classification.SECRET
)]


if __name__ == '__main__':
    tm.process()