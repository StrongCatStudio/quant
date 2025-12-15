# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *
from index_template import StrategyTemplate


class MA(StrategyTemplate):
    """
    MA指标类，继承自策略模板基类
    实现了移动平均线指标的计算功能
    """

    def init(self):
        """
        初始化MA指标参数
        
        默认参数:
        - periods: [5, 10, 20, 60] (移动平均线周期列表)
        - data_period: 120 (获取历史数据的周期数)
        - frequency: '1d' (默认周期)
        """
        # 设置默认参数
        self.periods = self.params.get('periods', [5, 10, 20, 60])
        self.data_period = self.params.get('data_period', 120)
        self.frequency = self.params.get('frequency', '1d')
        
        print(f"MA指标初始化完成，参数: {self.params}")

    def run(self, symbol=None):
        """
        执行MA指标计算
        
        参数:
        - symbol: 股票代码，如果提供则覆盖默认值
        
        返回:
        - ma_data: 包含日期和各周期MA值的DataFrame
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
                adjust=ADJUST_PREV, # ADJUST_PREV 前复权 ，ADJUST_NONE 不复权 ，ADJUST_POST 后复权
                df=True
            )
            
            # 计算MA指标
            ma_data = self._calculate_ma(history_data)
            
            # 打印最新的MA值
            latest_values = ", ".join([f"MA{period}={ma_data[f'ma{period}'].iloc[-1]:.2f}" for period in self.periods])
            print(f"[{current_symbol}] MA指标计算完成，最新值: {latest_values}")
            
            return ma_data
            
        except Exception as e:
            print(f"计算MA指标时发生错误: {e}")
            return None

    def _calculate_ma(self, data):
        """
        内部方法：计算MA指标
        
        参数:
        - data: 包含close字段的DataFrame
        
        返回:
        - data: 添加了各周期MA字段的DataFrame
        """
        # 计算各周期的移动平均线
        for period in self.periods:
            data[f'ma{period}'] = data['close'].rolling(window=period).mean()
        
        # 过滤掉指标计算所需的历史数据，只保留完整的MA数据
        result = data.dropna(subset=[f'ma{max(self.periods)}'])
        
        return result


# 测试MA指标类
if __name__ == '__main__':
    set_token('a92a48cc54c20bf7a94dc774487b755f36ad4f59')
    # 创建MA指标实例
    ma = MA()
    
    # 设置参数
    ma.setParam(
        periods=[5, 10, 20, 60],
        data_period=120,
        frequency='1d'
    )
    
    # 初始化
    ma.init()
    
    # 测试1：使用默认股票代码
    print("\n=== 测试1：使用默认股票代码 ===")
    ma_data = ma.run()
    
    # 测试2：传入特定股票代码
    print("\n=== 测试2：传入特定股票代码 ===")
    ma_data_sz = ma.run(symbol='SZSE.300888')
    
    # 打印结果
    if ma_data is not None:
        print("\n默认股票代码MA指标数据（最近5条）:")
        columns_to_print = ['bob'] + [f'ma{period}' for period in ma.periods]
        print(ma_data[columns_to_print].tail())