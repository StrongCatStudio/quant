# coding=utf-8
from __future__ import print_function, absolute_import
from gm.api import *
from index_template import StrategyTemplate


class EMA(StrategyTemplate):
    """
    EMA指标类，继承自策略模板基类
    实现了指数移动平均线指标的计算功能，支持嵌套EMA计算
    """

    def init(self):
        """
        初始化EMA指标参数
        
        默认参数:
        - periods: [5, 10, 20, 60] (指数移动平均线周期列表)
        - data_period: 120 (获取历史数据的周期数)
        - frequency: '1d' (默认周期)
        """
        # 设置默认参数
        self.periods = self.params.get('periods', [12, 26, 50])
        self.data_period = self.params.get('data_period', 120)
        self.frequency = self.params.get('frequency', '1d')
        
        print(f"EMA指标初始化完成，参数: {self.params}")

    def run(self, symbol=None, nested_periods=None):
        """
        执行EMA指标计算
        
        参数:
        - symbol: 股票代码，如果提供则覆盖默认值
        - nested_periods: 嵌套EMA计算的周期列表，例如[10, 10]表示EMA(EMA(C,10),10)
        
        返回:
        - ema_data: 包含日期、各周期EMA值以及嵌套EMA值的DataFrame
        """
        try:
            # 如果提供了symbol参数，则使用它；否则使用默认值
            current_symbol = symbol or self.params.get('symbol', 'SHSE.000001')
            
            # 获取历史数据，需要包含足够的K线来计算指标
            # 嵌套计算需要更多的数据，因此增加数据周期
            required_count = self.data_period
            if nested_periods:
                # 为嵌套计算预留更多数据
                required_count += sum(nested_periods) * 2
                
            history_data = history_n(
                symbol=current_symbol,
                frequency=self.frequency,
                count=required_count,
                fields='bob,close',
                adjust=ADJUST_PREV, # ADJUST_PREV 前复权 ，ADJUST_NONE 不复权 ，ADJUST_POST 后复权
                df=True
            )
            
            # 检查是否有足够的数据
            if history_data is None or len(history_data) == 0:
                print(f"[{current_symbol}] 无法获取历史数据")
                return None
                
            # 计算EMA指标
            ema_data = self._calculate_ema(history_data)
            
            # 计算嵌套EMA
            if nested_periods and len(nested_periods) > 0:
                ema_data = self._calculate_nested_ema(ema_data, nested_periods)
            
            # 打印最新的EMA值
            latest_values = []
            for period in self.periods:
                if f'ema{period}' in ema_data.columns:
                    latest_values.append(f"EMA{period}={ema_data[f'ema{period}'].iloc[-1]:.2f}")
            
            if nested_periods:
                nested_name = "EMA" + "".join([f"({period})" for period in nested_periods])
                column_name = f"ema_{'_'.join(map(str, nested_periods))}"
                if column_name in ema_data.columns:
                    latest_values.append(f"{nested_name}={ema_data[column_name].iloc[-1]:.2f}")
                
            print(f"[{current_symbol}] EMA指标计算完成，最新值: {', '.join(latest_values)}")
            
            return ema_data
            
        except Exception as e:
            print(f"计算EMA指标时发生错误: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _calculate_ema(self, data):
        """
        内部方法：计算EMA指标
        
        参数:
        - data: 包含close字段的DataFrame
        
        返回:
        - data: 添加了各周期EMA字段的DataFrame
        """
        # 确保基本字段存在
        if data is None or len(data) == 0:
            return data
            
        # 计算各周期的指数移动平均线
        for period in self.periods:
            # 使用pandas的ewm方法计算指数移动平均
            # alpha = 2 / (period + 1)
            data[f'ema{period}'] = data['close'].ewm(span=period, adjust=False).mean()
        
        # 过滤掉指标计算所需的历史数据，只保留完整的EMA数据
        if self.periods:
            # 只过滤掉最大周期的数据，确保保留close等基本字段
            max_period = max(self.periods)
            data = data.dropna(subset=[f'ema{max_period}'])
        
        return data

    def _calculate_nested_ema(self, data, nested_periods):
        """
        内部方法：计算嵌套EMA指标
        
        参数:
        - data: 包含close字段和基础EMA字段的DataFrame
        - nested_periods: 嵌套周期列表，例如[10, 10]
        
        返回:
        - data: 添加了嵌套EMA字段的DataFrame
        """
        # 确保基本字段存在
        if data is None or len(data) == 0 or 'close' not in data.columns:
            return data
            
        # 从收盘价开始计算
        current_data = data['close'].copy()
        
        # 依次计算每一层的EMA
        for i, period in enumerate(nested_periods):
            current_data = current_data.ewm(span=period, adjust=False).mean()
        
        # 将结果添加到DataFrame中
        column_name = f"ema_{'_'.join(map(str, nested_periods))}"
        data[column_name] = current_data
        
        # 过滤掉不完整的数据，但保持基本字段
        if column_name in data.columns:
            # 只删除该列为空的行，而不是整个DataFrame
            data = data.dropna(subset=[column_name])
        
        return data


# 测试EMA指标类
if __name__ == '__main__':
    set_token('a92a48cc54c20bf7a94dc774487b755f36ad4f59')
    
    # 方法1：使用嵌套周期参数
    print("=== 方法1：使用嵌套周期参数 ===")
    ema = EMA()
    ema.setParam(
        periods=[10],  # 基础周期
        data_period=120,
        frequency='1d'
    )
    ema.init()
    
    # 计算EMA(EMA(C,10),10)
    print("\n=== 计算EMA(EMA(C,10),10) ===")
    ema_data = ema.run(symbol='SZSE.300888', nested_periods=[10, 10])
    
    if ema_data is not None and len(ema_data) > 0:
        columns_to_show = ['bob', 'close', 'ema10']
        nested_col_name = 'ema_10_10'
        if nested_col_name in ema_data.columns:
            columns_to_show.append(nested_col_name)
        print("\n指标数据（最近5条）:")
        print(ema_data[columns_to_show].tail())
    else:
        print("未能获取到有效的EMA数据")
    
    # 方法2：手动计算嵌套EMA
    print("\n=== 方法2：手动计算嵌套EMA ===")
    ema2 = EMA()
    ema2.setParam(
        periods=[],  # 不计算基础周期
        data_period=120,
        frequency='1d'
    )
    ema2.init()
    
    # 先获取原始数据
    ema2_data = ema2.run(symbol='SZSE.300888')
    
    if ema2_data is not None and len(ema2_data) > 0:
        # 确保有足够数据再进行计算
        if len(ema2_data) > 10:
            # 手动计算第一层EMA10
            ema2_data['ema10_1'] = ema2_data['close'].ewm(span=10, adjust=False).mean()
            # 手动计算第二层EMA10
            ema2_data['ema10_2'] = ema2_data['ema10_1'].ewm(span=10, adjust=False).mean()
            
            print("\n手动计算的嵌套EMA数据（最近5条）:")
            print(ema2_data[['bob', 'close', 'ema10_1', 'ema10_2']].tail())
        else:
            print("数据不足，无法计算嵌套EMA")
    else:
        print("未能获取到有效的数据")