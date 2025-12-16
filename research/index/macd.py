# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *
from index_template import StrategyTemplate
import numpy as np


class MACD(StrategyTemplate):
    """
    MACD指标类，继承自策略模板基类
    实现了MACD指标的计算功能
    """

    def init(self):
        """
        初始化MACD指标参数
        
        默认参数:
        - fast_period: 12 (快线周期)
        - slow_period: 26 (慢线周期)
        - signal_period: 9 (信号线周期)
        - data_period: 120 (获取历史数据的周期数)
        - frequency: '1d' (默认周期)
        """
        # 设置默认参数
        self.fast_period = self.params.get('fast_period', 12)
        self.slow_period = self.params.get('slow_period', 26)
        self.signal_period = self.params.get('signal_period', 9)
        self.data_period = self.params.get('data_period', 120)
        self.frequency = self.params.get('frequency', '1d')
        
        print(f"MACD指标初始化完成，参数: {self.params}")

    def run(self, symbol=None):
        """
        执行MACD指标计算
        
        参数:
        - symbol: 股票代码，如果提供则覆盖默认值
        
        返回:
        - macd_data: 包含日期、DIF、DEA、BAR的DataFrame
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
            
            # 计算MACD指标
            macd_data = self._calculate_macd(history_data)
            
            print(f"[{current_symbol}] MACD指标计算完成，最新值: DIF={macd_data['dif'].iloc[-1]:.2f}, DEA={macd_data['dea'].iloc[-1]:.2f}, BAR={macd_data['bar'].iloc[-1]:.2f}")
            return macd_data
            
        except Exception as e:
            print(f"计算MACD指标时发生错误: {e}")
            return None

    def _calculate_macd(self, data):
        """
        内部方法：计算MACD指标
        
        参数:
        - data: 包含close字段的DataFrame
        
        返回:
        - data: 添加了dif, dea, bar字段的DataFrame
        """
        # 计算快线和慢线的指数移动平均
        fast_ema = data['close'].ewm(span=self.fast_period, adjust=False).mean()
        slow_ema = data['close'].ewm(span=self.slow_period, adjust=False).mean()
        
        # 计算DIF线（快线-慢线）
        data['dif'] = fast_ema - slow_ema
        
        # 计算DEA线（DIF的指数移动平均）
        data['dea'] = data['dif'].ewm(span=self.signal_period, adjust=False).mean()
        
        # 计算BAR柱状图（DIF-DEA的2倍）
        data['bar'] = (data['dif'] - data['dea']) * 2
        
        # 过滤掉指标计算所需的历史数据，只保留完整的MACD数据
        result = data.dropna(subset=['dif', 'dea', 'bar'])
        
        return result


# 测试MACD指标类
if __name__ == '__main__':
    set_token('a92a48cc54c20bf7a94dc774487b755f36ad4f59')
    # 创建MACD指标实例
    macd = MACD()
    
    # 设置参数
    macd.setParam(
        fast_period=12,
        slow_period=26,
        signal_period=9,
        data_period=120,
        frequency='1d'
    )
    
    # 初始化
    macd.init()
    
    # 测试1：使用默认股票代码
    print("\n=== 测试1：使用默认股票代码 ===")
    macd_data = macd.run()
    
    # 测试2：传入特定股票代码
    print("\n=== 测试2：传入特定股票代码 ===")
    macd_data_sz = macd.run(symbol='SZSE.300888')
    
    # 打印结果
    if macd_data is not None:
        print("\n默认股票代码MACD指标数据（最近5条）:")
        print(macd_data[['bob', 'dif', 'dea', 'bar']].tail())