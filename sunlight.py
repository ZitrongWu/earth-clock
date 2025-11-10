import numpy as np
from datetime import datetime,timezone
import math

def apply_day_night_effect(vertices, triangles, face_colors, date_time=None):
    """
    根据实时时间计算太阳角度，应用昼夜效果
    
    参数:
    vertices: list of [x, y, z] - 顶点坐标集合
    triangles: list of [v1, v2, v3] - 三角形集合，每个元素是顶点索引
    face_colors: list of 'rgb(r,g,b)' - 三角形颜色列表
    date_time: datetime对象，如果为None则使用当前时间
    
    返回:
    list of 'rgb(r,g,b)' - 应用昼夜效果后的三角形颜色列表
    """
    
    if date_time is None:
        date_time = datetime.now(timezone.utc)
    
    # 1. 计算太阳方向向量（简化模型）
    sun_direction = calculate_sun_direction(date_time)
    
    # 2. 为每个三角形计算法向量和光照强度
    updated_colors = []
    
    for i, triangle in enumerate(triangles):
        # 获取三角形的三个顶点
        v1 = np.array(vertices[triangle[0]])
        v2 = np.array(vertices[triangle[1]]) 
        v3 = np.array(vertices[triangle[2]])
        
        # 计算三角形法向量
        normal = calculate_triangle_normal(v1, v2, v3)
        
        # 计算光照强度（点积）
        light_intensity = np.dot(normal, sun_direction)
        
        # 将光照强度从[-1,1]映射到[0,1]
        light_intensity = max(0, min(1, (light_intensity + 1) / 2))
        
        # 应用昼夜效果到颜色
        original_color = face_colors[i]
        updated_color = apply_lighting_to_color(original_color, light_intensity)
        updated_colors.append(updated_color)
    
    return updated_colors

def calculate_sun_direction(date_time):
    """
    根据日期时间计算太阳方向向量（简化模型）
    返回归一化的太阳方向向量 [x, y, z]
    """
    # 获取年内的天数 (1-365)
    day_of_year = date_time.timetuple().tm_yday
    
    # 获取一天内的时间 (0-1)
    hour = date_time.hour
    minute = date_time.minute
    time_of_day = (hour * 60 + minute) / (24 * 60)
    
    # 计算太阳赤纬（季节变化，简化模型）
    # 夏至约在6月21日（day 172），冬至约在12月21日（day 355）
    declination = 23.45 * math.sin(2 * math.pi * (day_of_year - 80) / 365)
    declination_rad = math.radians(declination)
    
    # 计算太阳时角（一天内的位置）
    # 正午太阳在正上方，午夜在正下方
    hour_angle = 2 * math.pi * time_of_day  # -π 到 π

    # 计算太阳方向向量
    x = math.cos(declination_rad) * math.cos(hour_angle)
    y = math.cos(declination_rad) * math.sin(hour_angle) 
    z = math.sin(declination_rad)
    
    sun_vector = np.array([x, y, z])
    
    # 归一化
    return sun_vector / np.linalg.norm(sun_vector)

def calculate_triangle_normal(v1, v2, v3):
    """
    计算三角形法向量
    """
    edge1 = v2 - v1
    edge2 = v3 - v1
    normal = np.cross(edge1, edge2)
    
    # 归一化法向量
    norm = np.linalg.norm(normal)
    if norm > 0:
        normal = normal / norm
    
    return normal

def apply_lighting_to_color(color_str, light_intensity):
    """
    根据光照强度调整颜色亮度
    
    参数:
    color_str: 'rgb(r,g,b)' 格式的颜色字符串
    light_intensity: 光照强度 (0-1)
    
    返回:
    调整后的颜色字符串
    """
    # 解析颜色字符串
    rgb_str = color_str[4:-1]  # 去掉 'rgb(' 和 ')'
    r, g, b = [int(x) for x in rgb_str.split(',')]
    
    # 定义昼夜效果参数
    if light_intensity > 0.5:
        # 白天：正常亮度
        brightness_factor = 1.0
    # elif light_intensity > 0.4:
    #     # 黄昏/黎明：稍微变暗
    #     brightness_factor = 0.7 + 0.3 * (light_intensity - 0.4) / 0.3
    # elif light_intensity > 0.1:
    #     # 黑夜边缘：明显变暗
    #     brightness_factor = 0.3 + 0.4 * (light_intensity - 0.1) / 0.3
    else:
        # 完全黑夜：很暗
        brightness_factor = 0.5
    
    # 应用亮度调整
    r_new = int(r * brightness_factor)
    g_new = int(g * brightness_factor)
    b_new = int(b * brightness_factor)
    
    # 确保颜色值在有效范围内
    r_new = max(0, min(255, r_new))
    g_new = max(0, min(255, g_new))
    b_new = max(0, min(255, b_new))
    
    return f'rgb({r_new},{g_new},{b_new})'

# # 使用示例
# def example_usage():
#     """
#     使用示例
#     """
#     # 示例数据
#     vertices = [
#         [0, 0, 1], [1, 0, 0], [0, 1, 0],  # 三个顶点
#         [-1, 0, 0], [0, -1, 0], [0, 0, -1]  # 更多顶点
#     ]
    
#     triangles = [
#         [0, 1, 2],  # 第一个三角形
#         [0, 2, 3],  # 第二个三角形
#         [0, 3, 4],  # 第三个三角形
#         [0, 4, 1]   # 第四个三角形
#     ]
    
#     face_colors = [
#         'rgb(255,0,0)',   # 红色
#         'rgb(0,255,0)',   # 绿色  
#         'rgb(0,0,255)',   # 蓝色
#         'rgb(255,255,0)'  # 黄色
#     ]
    
#     # 应用昼夜效果
#     # 使用当前时间
#     updated_colors = apply_day_night_effect(vertices, triangles, face_colors)
    
#     # 使用特定时间
#     # specific_time = datetime(2024, 6, 21, 12, 0, 0)  # 夏至正午
#     # updated_colors = apply_day_night_effect(vertices, triangles, face_colors, specific_time)
    
#     print("原始颜色:", face_colors)
#     print("更新后颜色:", updated_colors)
    
#     return updated_colors

# # 在Mesh3d中使用
# def create_mesh3d_with_day_night(vertices, triangles, face_colors, date_time=None):
#     """
#     创建带昼夜效果的Mesh3d图形
#     """
#     # 应用昼夜效果
#     day_night_colors = apply_day_night_effect(vertices, triangles, face_colors, date_time)
    
#     # 准备Mesh3d数据
#     vertices_array = np.array(vertices)
#     triangles_array = np.array(triangles).flatten()
    
#     fig = go.Figure()
    
#     fig.add_trace(go.Mesh3d(
#         x=vertices_array[:, 0],
#         y=vertices_array[:, 1],
#         z=vertices_array[:, 2],
#         i=triangles_array[0::3],
#         j=triangles_array[1::3],
#         k=triangles_array[2::3],
#         facecolor=day_night_colors,
#         lighting=dict(
#             ambient=0.3,
#             diffuse=0.7,
#             specular=0.1
#         ),
#         showscale=False
#     ))
    
#     return fig

# 运行示例
# if __name__ == "__main__":
    # example_usage()

import plotly.graph_objects as go
import numpy as np
from datetime import datetime

def add_equatorial_clock(fig, date_time=None, earth_radius=1.0, clock_radius=1.3):
    """
    在地球赤道外围添加24小时表盘，正午十二点方向指向太阳
    
    参数:
    fig: plotly图形对象
    vertices: 地球顶点坐标列表
    date_time: 日期时间对象，如果为None则使用当前时间
    earth_radius: 地球半径（用于缩放）
    clock_radius: 表盘半径（相对于地球半径）
    """
    
    if date_time is None:
        date_time = datetime.now(timezone.utc)
    
    # 计算太阳方向（使用之前定义的函数）
    sun_direction = calculate_sun_direction(date_time)
    
    # 计算表盘相对于太阳的旋转角度
    # 太阳在正午时，表盘12点方向应对准太阳
    sun_hour_angle = np.arctan2(sun_direction[1], sun_direction[0])  # 太阳在xy平面的角度
    rotation_angle = sun_hour_angle - np.pi +  np.pi/12 # 旋转表盘使12点对准太阳
    
    # 表盘参数
    clock_radius_actual = earth_radius * clock_radius
    hour_ticks_radius = clock_radius_actual
    hour_labels_radius = clock_radius_actual * 1.1
    
    # 生成表盘圆圈
    theta = np.linspace(0, 2*np.pi, 100)
    clock_circle_x = clock_radius_actual * np.cos(theta)
    clock_circle_y = clock_radius_actual * np.sin(theta)
    clock_circle_z = np.zeros_like(theta)  # 在赤道平面
    
    # 应用旋转
    clock_circle_x_rotated = clock_circle_x * np.cos(rotation_angle) - clock_circle_y * np.sin(rotation_angle)
    clock_circle_y_rotated = clock_circle_x * np.sin(rotation_angle) + clock_circle_y * np.cos(rotation_angle)
    
    # 添加表盘圆圈
    fig.add_trace(go.Scatter3d(
        x=clock_circle_x_rotated,
        y=clock_circle_y_rotated,
        z=clock_circle_z,
        mode='lines',
        line=dict(color='white', width=2),
        name='表盘'
    ))
    
    # 添加小时刻度
    for hour in range(24):
        # 计算刻度位置（未旋转）
        angle = -1 * hour * (2*np.pi / 24)  # 24小时制
        
        # 刻度起点和终点
        tick_inner_radius = clock_radius_actual * 0.95
        tick_outer_radius = clock_radius_actual * 1.05
        
        tick_x = [tick_inner_radius * np.cos(angle), tick_outer_radius * np.cos(angle)]
        tick_y = [tick_inner_radius * np.sin(angle), tick_outer_radius * np.sin(angle)]
        tick_z = [0, 0]
        
        # 应用旋转
        tick_x_rotated = [x * np.cos(rotation_angle) - y * np.sin(rotation_angle) for x, y in zip(tick_x, tick_y)]
        tick_y_rotated = [x * np.sin(rotation_angle) + y * np.cos(rotation_angle) for x, y in zip(tick_x, tick_y)]
        
        # 添加刻度线
        fig.add_trace(go.Scatter3d(
            x=tick_x_rotated,
            y=tick_y_rotated,
            z=tick_z,
            mode='lines',
            line=dict(
                color='white', 
                width=3 if hour % 6 == 0 else 1.5  # 主要刻度更粗
            ),
            showlegend=False
        ))
        
        # 添加小时标签
        if hour % 3 == 0:  # 每3小时显示一个标签
            label_radius = hour_labels_radius
            label_x = label_radius * np.cos(angle)
            label_y = label_radius * np.sin(angle)
            
            # 应用旋转
            label_x_rotated = label_x * np.cos(rotation_angle) - label_y * np.sin(rotation_angle)
            label_y_rotated = label_x * np.sin(rotation_angle) + label_y * np.cos(rotation_angle)
            
            # 显示小时数字（24小时制）
            hour_display = hour if hour <= 12 else hour - 12
            if hour_display == 0:
                hour_display = 12
            
            fig.add_trace(go.Scatter3d(
                x=[label_x_rotated],
                y=[label_y_rotated],
                z=[0],
                mode='text',
                text=[str(hour_display)],
                textfont=dict(color='white', size=14),
                showlegend=False
            ))
    
    # 添加太阳方向指示器
    sun_indicator_length = clock_radius_actual * 0.2
    sun_indicator_x = [0, sun_direction[0] * sun_indicator_length]
    sun_indicator_y = [0, sun_direction[1] * sun_indicator_length]
    sun_indicator_z = [0, sun_direction[2] * sun_indicator_length]
    
    fig.add_trace(go.Scatter3d(
        x=sun_indicator_x,
        y=sun_indicator_y,
        z=sun_indicator_z,
        mode='lines+markers',
        line=dict(color='yellow', width=4),
        marker=dict(size=6, color='yellow'),
        name='太阳方向'
    ))
    
    # 添加当前时间指针
    # current_hour = date_time.hour + date_time.minute / 60
    # pointer_angle = current_hour * (2*np.pi / 24) + rotation_angle
    
    # pointer_length = clock_radius_actual * 0.8
    # pointer_x = [0, pointer_length * np.cos(pointer_angle)]
    # pointer_y = [0, pointer_length * np.sin(pointer_angle)]
    # pointer_z = [0, 0]
    
    # fig.add_trace(go.Scatter3d(
    #     x=pointer_x,
    #     y=pointer_y,
    #     z=pointer_z,
    #     mode='lines',
    #     line=dict(color='red', width=4),
    #     name='当前时间'
    # ))
    
    return fig

# def create_earth_with_equatorial_clock(vertices, triangles, face_colors, date_time=None):
#     """
#     创建带赤道表盘的地球
#     """
#     if date_time is None:
#         date_time = datetime.now()
    
#     # 应用昼夜效果
#     day_night_colors = apply_day_night_effect_with_terminator(vertices, triangles, face_colors, date_time)
    
#     # 准备Mesh3d数据
#     vertices_array = np.array(vertices)
#     triangles_array = np.array(triangles).flatten()
    
#     fig = go.Figure()
    
#     # 添加地球
#     fig.add_trace(go.Mesh3d(
#         x=vertices_array[:, 0],
#         y=vertices_array[:, 1],
#         z=vertices_array[:, 2],
#         i=triangles_array[0::3],
#         j=triangles_array[1::3],
#         k=triangles_array[2::3],
#         facecolor=day_night_colors,
#         lighting=dict(ambient=0.2, diffuse=0.8, specular=0.05),
#         showscale=False,
#         name='地球'
#     ))
    
#     # 添加赤道表盘
#     fig = add_equatorial_clock(fig, vertices, date_time)
    
#     # 更新布局
#     fig.update_layout(
#         title=dict(
#             text=f"3D Earth with Equatorial Clock<br>{date_time.strftime('%Y-%m-%d %H:%M')}",
#             x=0.5,
#             font=dict(size=16)
#         ),
#         scene=dict(
#             xaxis=dict(visible=False, showbackground=False),
#             yaxis=dict(visible=False, showbackground=False),
#             zaxis=dict(visible=False, showbackground=False),
#             bgcolor='rgb(5,5,15)',
#             camera=dict(
#                 eye=dict(x=2.0, y=2.0, z=1.5)
#             ),
#             aspectmode='data'
#         ),
#         width=1000,
#         height=800
#     )
    
#     return fig

# 辅助函数：计算地球的近似半径
def estimate_earth_radius(vertices):
    """
    从顶点数据估算地球半径
    """
    distances = [np.linalg.norm(vertex) for vertex in vertices]
    return np.mean(distances)

# 使用示例
# def example_earth_with_clock():
#     """
#     创建带赤道表盘的地球示例
#     """
#     # 生成简单的球体顶点（示例）
#     lon_res = 30
#     lat_res = 15
#     u = np.linspace(0, 2 * np.pi, lon_res)
#     v = np.linspace(0, np.pi, lat_res)
#     u, v = np.meshgrid(u, v)
    
#     vertices = []
#     for i in range(lat_res):
#         for j in range(lon_res):
#             x = np.sin(v[i,j]) * np.cos(u[i,j])
#             y = np.sin(v[i,j]) * np.sin(u[i,j])
#             z = np.cos(v[i,j])
#             vertices.append([x, y, z])
    
#     # 生成三角形（简化）
#     triangles = []
#     for i in range(lat_res-1):
#         for j in range(lon_res-1):
#             idx1 = i * lon_res + j
#             idx2 = i * lon_res + j + 1
#             idx3 = (i+1) * lon_res + j
#             idx4 = (i+1) * lon_res + j + 1
            
#             triangles.extend([[idx1, idx2, idx3], [idx2, idx4, idx3]])
    
#     # 简单颜色
#     face_colors = ['rgb(100,150,200)'] * len(triangles)
    
#     # 创建带表盘的地球
#     test_time = datetime(2024, 6, 21, 15, 30, 0)  # 测试时间：下午3:30
#     fig = create_earth_with_equatorial_clock(vertices, triangles, face_colors, test_time)
    
#     fig.show()

# if __name__ == "__main__":
#     example_earth_with_clock()