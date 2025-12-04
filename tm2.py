#!/usr/bin/env python3
# coding=utf-8
from pytm.pytm import TM, Server, Data, Dataflow, Boundary, Actor, Lambda, Classification, Datastore

tm = TM('my test tm')
tm.description = 'another test tm'
tm.isOrdered = True

# 边界
user_web = Boundary('user/web')
web_db = Boundary('web/db')

# 实体
user = Actor('user')
user.inBoundary = user_web

web = Server('web server')
web.OS = 'centos'
web.isHardened = True  # 问题点
web.sourceCode = 'server/web.cc'

db = Datastore('sql db')
db.OS = 'centos'
db.isHardened = False
db.inBoundary = web_db
db.isSQL = True
db.inScope = False
db.sourceCode = 'model/schema.sql'  # 问题点

comment = Data(
    name='评论',
    description='评论在html或markdown',
    classification=Classification.PUBLIC,
    isPII=False,
    isCredentials=False,
    isStored=True,
    isSourceEncryptedAtRest=False,
    isDestEncryptedAtRest=True
)

results = Data(
    name='结果',
    description='返回用户插入评论内容',
    classification=Classification.SENSITIVE,
    isPII=False,
    isCredentials=False,
    isStored=True,
    isSourceEncryptedAtRest=False,
    isDestEncryptedAtRest=True
)

my_lambda = Lambda('cleanDbEvery6Hours')
my_lambda.hasAccessControl = True
my_lambda.inBoundary = web_db

# 数据流
user2web = Dataflow(user, web, '用户插入评论')
user2web.protocol = 'HTTPS'
user.dstPort = 443
user2web.data = comment

web2user = Dataflow(web, user, '评论已保存')
web2user.protocol = 'HTTPS'

web2db = Dataflow(web, db, '插入用户输入的评论')
web2db.protocol = 'MySQL'
web2db.dstPort = 3306

db2web = Dataflow(db, web, '返回评论内容')
db2web.protocol = 'MySQL'
db2web.data = results

# print(tm.process())
tm.process()
