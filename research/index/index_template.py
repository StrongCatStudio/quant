# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *


class StrategyTemplate:
    """
    策略模板基类，提供统一的接口定义
    """

    def __init__(self):
        self.params = {}  # 存储策略参数

    def setParam(self, **kwargs):
        self.params.update(kwargs)

    def init(self):
        raise NotImplementedError("子类必须实现init方法")

    def run(self, symbol=None):
        """
        策略运行方法
        
        参数:
        - symbol: 股票代码，可选参数，用于指定要运行的股票
        """
        raise NotImplementedError("子类必须实现run方法")