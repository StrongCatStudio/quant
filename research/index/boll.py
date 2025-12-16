# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *
from index_template import StrategyTemplate
import numpy as np


class BOLL(StrategyTemplate):
    """
    BOLL指标类，继承自策略模板基类
    实现了布林带指标的计算功能
    """

    def init(self):
        """
        初始化BOLL指标参数
        
        默认参数:
        - period: 20 (布林带周期)
        - std_multiplier: 2 (标准差倍数)
        - data_period: 120 (获取历史数据的周期数)
        - frequency: '1d' (默认周期)
        """
        # 设置默认参数
        self.period = self.params.get('period', 20)
        self.std_multiplier = self.params.get('std_multiplier', 2)
        self.data_period = self.params.get('data_period', 120)
        self.frequency = self.params.get('frequency', '1d')
        
        print(f"BOLL指标初始化完成，参数: {self.params}")

    def run(self, symbol=None):
        """
        执行BOLL指标计算
        
        参数:
        - symbol: 股票代码，如果提供则覆盖默认值
        
        返回:
        - boll_data: 包含日期、中轨、上轨、下轨的DataFrame
        """
        try:
            # 如果提供了symbol参数，则使用它；否则使用默认值
            current_symbol = symbol or self.params.get('symbol', 'SHSE.000001')
            
            # 获取历史数据，需要包含足够的K线来计算指标
            history_data = history_n(
                symbol=current_symbol,
                frequency=self.frequency,
                count=self.data_period,
                fields='bob,close',
                adjust=ADJUST_PREV, #ADJUST_PREV 前复权 ，ADJUST_NONE 不复权 ，ADJUST_POST 后复权
                df=True
            )
            
            # 计算BOLL指标
            boll_data = self._calculate_boll(history_data)
            
            print(f"[{current_symbol}] BOLL指标计算完成，最新值: 中轨={boll_data['middle_band'].iloc[-1]:.2f}, 上轨={boll_data['upper_band'].iloc[-1]:.2f}, 下轨={boll_data['lower_band'].iloc[-1]:.2f}")
            return boll_data
            
        except Exception as e:
            print(f"计算BOLL指标时发生错误: {e}")
            return None

    def _calculate_boll(self, data):
        """
        内部方法：计算BOLL指标
        
        参数:
        - data: 包含close字段的DataFrame
        
        返回:
        - data: 添加了middle_band, upper_band, lower_band字段的DataFrame
        """
        # 计算中轨（移动平均线）
        data['middle_band'] = data['close'].rolling(window=self.period).mean()
        
        # 计算标准差
        data['std'] = data['close'].rolling(window=self.period).std()
        
        # 计算上轨和下轨
        data['upper_band'] = data['middle_band'] + (data['std'] * self.std_multiplier)
        data['lower_band'] = data['middle_band'] - (data['std'] * self.std_multiplier)
        
        # 过滤掉指标计算所需的历史数据，只保留完整的BOLL数据
        result = data.dropna(subset=['middle_band', 'upper_band', 'lower_band'])
        
        return result


# 测试BOLL指标类
if __name__ == '__main__':
    set_token('a92a48cc54c20bf7a94dc774487b755f36ad4f59')
    # 创建BOLL指标实例
    boll = BOLL()
    
    # 设置参数
    boll.setParam(
        period=20,
        std_multiplier=2,
        data_period=120,
        frequency='1d'
    )
    
    # 初始化
    boll.init()
    
    # 测试1：使用默认股票代码
    print("\n=== 测试1：使用默认股票代码 ===")
    boll_data = boll.run()
    
    # 测试2：传入特定股票代码
    print("\n=== 测试2：传入特定股票代码 ===")
    boll_data_sz = boll.run(symbol='SZSE.300888')
    
    # 打印结果
    if boll_data is not None:
        print("\n默认股票代码BOLL指标数据（最近5条）:")
        print(boll_data[['bob', 'middle_band', 'upper_band', 'lower_band']].tail())