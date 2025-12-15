# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *
from index_template import StrategyTemplate


class KDJ(StrategyTemplate):
    """
    KDJ指标类，继承自策略模板基类
    实现了KDJ指标的计算功能
    """

    def init(self):
        """
        初始化KDJ指标参数
        
        默认参数:
        - fastk_period: 9 (快速K线周期)
        - slowk_period: 3 (慢速K线周期)
        - slowd_period: 3 (慢速D线周期)
        - frequency: '1d' (默认周期)
        """
        # 设置默认参数
        self.fastk_period = self.params.get('fastk_period', 9)
        self.slowk_period = self.params.get('slowk_period', 3)
        self.slowd_period = self.params.get('slowd_period', 3)
        self.data_period = self.params.get('data_period', 120)
        self.frequency = self.params.get('frequency', '1d')
        
        print(f"KDJ指标初始化完成，参数: {self.params}")

    def run(self, symbol=None):
        """
        执行KDJ指标计算
        
        参数:
        - symbol: 股票代码，如果提供则覆盖默认值
        
        返回:
        - kdj_data: 包含日期、K值、D值、J值的DataFrame
        """
        try:
            # 如果提供了symbol参数，则使用它；否则使用默认值
            current_symbol = symbol or self.params.get('symbol', 'SHSE.000001')
            
            # 获取历史数据，需要包含足够的K线来计算指标
            history_data = history_n(
                symbol=current_symbol,
                frequency=self.frequency,
                count=self.data_period,
                fields='bob,high,low,close',
                adjust=ADJUST_PREV, #ADJUST_PREV 前复权 ，ADJUST_NONE 不复权 ，ADJUST_POST 后复权
                df=True
            )
            #print(history_data)
            # 计算KDJ指标
            kdj_data = self._calculate_kdj(history_data)
            
            print(f"[{current_symbol}] KDJ指标计算完成，最新值: K={kdj_data['k'].iloc[-1]:.2f}, D={kdj_data['d'].iloc[-1]:.2f}, J={kdj_data['j'].iloc[-1]:.2f}")
            return kdj_data
            
        except Exception as e:
            print(f"计算KDJ指标时发生错误: {e}")
            return None

    def _calculate_kdj(self, data):
        """
        内部方法：计算KDJ指标
        
        参数:
        - data: 包含high, low, close字段的DataFrame
        
        返回:
        - data: 添加了k, d, j字段的DataFrame
        """
        # 计算RSV值
        data['lowest_low'] = data['low'].rolling(window=self.fastk_period).min()
        data['highest_high'] = data['high'].rolling(window=self.fastk_period).max()
        data['rsv'] = (data['close'] - data['lowest_low']) / (data['highest_high'] - data['lowest_low']) * 100
        print(data['lowest_low'])
        print(data['highest_high'])
        print(data['rsv'])
        # 计算K值
        data['k'] = data['rsv'].ewm(alpha=1/self.slowk_period, adjust=False).mean()
        
        # 计算D值
        data['d'] = data['k'].ewm(alpha=1/self.slowd_period, adjust=False).mean()
        
        # 计算J值
        data['j'] = 3 * data['k'] - 2 * data['d']
        
        # 过滤掉指标计算所需的历史数据，只保留完整的KDJ数据
        result = data.dropna(subset=['k', 'd', 'j'])
        
        return result


# 测试KDJ指标类
if __name__ == '__main__':
    set_token('a92a48cc54c20bf7a94dc774487b755f36ad4f59')
    # 创建KDJ指标实例
    kdj = KDJ()
    
    # 设置参数
    kdj.setParam(
        fastk_period=9,
        slowk_period=3,
        slowd_period=3,
        data_period=120,
        frequency='1d'
    )
    
    # 初始化
    kdj.init()
    
    # 测试1：使用默认股票代码
    print("\n=== 测试1：使用默认股票代码 ===")
    kdj_data = kdj.run()
    
    # 测试2：传入特定股票代码
    print("\n=== 测试2：传入特定股票代码 ===")
    kdj_data_sz = kdj.run(symbol='SZSE.300888')
    
    # 打印结果
    if kdj_data is not None:
        print("\n默认股票代码KDJ指标数据（最近5条）:")
        print(kdj_data[['bob', 'k', 'd', 'j']].tail())