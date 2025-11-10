import plotly.graph_objects as go
import numpy as np
import requests
import io
import os
from PIL import Image
from sunlight import apply_day_night_effect, add_equatorial_clock
from datetime import datetime

class EarthTextureManager:
    def __init__(self, local_texture_path="earth_texture.jpg"):
        self.local_texture_path = local_texture_path
        self.texture_urls = [
            "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Blue_Marble_2002.png/2048px-Blue_Marble_2002.png",
            "https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73909/world.topo.bathy.200412.3x5400x2700.jpg"
        ]
    
    def texture_exists(self):
        return os.path.exists(self.local_texture_path)
    
    def load_texture_from_local(self):
        try:
            print(f"从本地加载纹理: {self.local_texture_path}")
            img = Image.open(self.local_texture_path)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            return img
        except Exception as e:
            print(f"本地纹理加载失败: {e}")
            return None
    
    def download_texture(self, url_index=0):
        max_retries = 2
        for retry in range(max_retries):
            try:
                url = self.texture_urls[url_index]
                print(f"下载纹理: {url}")
                
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                
                img = Image.open(io.BytesIO(response.content))
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
                
                img.save(self.local_texture_path, "JPEG", quality=95)
                print(f"纹理已保存: {self.local_texture_path} (尺寸: {img.size})")
                return img
                
            except Exception as e:
                print(f"下载失败: {e}")
                if url_index < len(self.texture_urls) - 1:
                    return self.download_texture(url_index + 1)
        
        return None
    
    def get_texture(self):
        if self.texture_exists():
            img = self.load_texture_from_local()
            if img is not None:
                return img
        
        print("从网络下载纹理...")
        img = self.download_texture()
        return img

def Spherical2Cartesian(la,lo)->tuple:
    x_1 = np.cos(la) * np.cos(lo)
    y_1 = np.cos(la) * np.sin(lo)
    z_1 = np.sin(la)   
    return (x_1,y_1,z_1) 

def get_or_add_index(mapping, key):
    if key not in mapping:
        mapping[key] = len(mapping)
    return mapping[key]

def create_earth_with_mesh3d(local_texture_path="earth_texture.jpg"):
    """使用Mesh3d创建高质量纹理地球"""
    
    texture_manager = EarthTextureManager(local_texture_path)
    
    # 网格分辨率

    lat_res = 100  # 纬度点数
    # lon_res = lat_res * 2  # 经度点数


    v = np.linspace(-1.0*np.pi/2.0, np.pi/2.0, lat_res)

    # u, v = np.meshgrid(u, v)

    img = texture_manager.get_texture()
    
    if img is None:
        print("无法加载纹理")
        return None
    
    print(f"纹理尺寸: {img.size}")
    print("生成Mesh3d网格...")
    
    texture_width, texture_height = img.size
    texture_width = texture_width - 1
    texture_height = texture_height - 1

    # 生成顶点和颜色
    vertex_colors = []
    faces = []
    for i in v:
        lon_res = lat_res * 2 * np.cos(i)
        u = np.linspace(0, 2.0 * np.pi, int(lon_res))
        for j in u:
            # 生成三角形面
            faces.append([(i,j),
                          (i,j+2*np.pi/lon_res),
                          (i+np.pi/lat_res,j+2*np.pi/lon_res)])
            faces.append([(i,j),
                          (i+np.pi/lat_res,j+2*np.pi/lon_res),
                          (i+np.pi/lat_res,j)])
            # 生成三角形面
            faces.append([(i,j),
                          (i,j+2*np.pi/lon_res),
                          (i+np.pi/lat_res,j+2*np.pi/lon_res)])
            faces.append([(i,j),
                          (i+np.pi/lat_res,j+2*np.pi/lon_res),
                          (i+np.pi/lat_res,j)])

    face_index = []
    vertices = {}
    for tri in faces:
        face_index.append([get_or_add_index(vertices,tri[0]),
                           get_or_add_index(vertices,tri[1]),
                           get_or_add_index(vertices,tri[2])])
        
        # 纹理坐标映射
        tex_x = int((tri[0][1] / (2.0 * np.pi)) * texture_width)
        # 关键修复：翻转v坐标
        tex_y = int(-1*tri[0][0] / np.pi * texture_height + texture_height/2.0)
        

        # 获取纹理颜色
        pixel_color = img.getpixel((tex_x, tex_y))
        r, g, b = pixel_color[:3]
        vertex_colors.append(f'rgb({r},{g},{b})')
        


    print(f"顶点数: {len(vertices)}, 面数: {len(face_index)}")
    
    # 转换为numpy数组以便切片
    vertices_array = []
    for v in vertices.keys():
        car = Spherical2Cartesian(v[0],v[1])
        vertices_array.append([car[0],
                               car[1],
                               car[2]])
    vertices_array = np.array(vertices_array)
    faces_array = np.array(face_index)
    
    updated_colors = apply_day_night_effect(vertices_array, faces_array, vertex_colors)
    
    # 创建Mesh3d
    fig = go.Figure()
    
    fig.add_trace(go.Mesh3d(
        x=vertices_array[:, 0],
        y=vertices_array[:, 1],
        z=vertices_array[:, 2],
        i=faces_array[:,0],   # 第一个顶点的索引
        j=faces_array[:,1],   # 第二个顶点的索引  
        k=faces_array[:,2],   # 第三个顶点的索引
        facecolor=updated_colors,
        lighting=dict(
            ambient=0.8,      # 非常低的环境光
            diffuse=0.6,     # 很高的漫反射，形成强烈对比
            specular=0.2,    # 几乎无高光
            roughness=0.95
        ),
        lightposition=dict(x=500, y=0, z=0),  # 强方向光源
        showscale=False,
        flatshading=False
    ))
    
    fig.update_layout(
        title=dict(
            text="3D Earth - Mesh3D with True Colors",
            x=0.5,
            font=dict(size=18)
        ),
        scene=dict(
            xaxis=dict(visible=False, showbackground=False),
            yaxis=dict(visible=False, showbackground=False),
            zaxis=dict(visible=False, showbackground=False),
            bgcolor='rgb(10,10,30)',
            camera=dict(
                eye=dict(x=0, y=0, z=2.5)
            ),
            aspectmode='data'
        ),
        width=1000,
        height=700,
        margin=dict(l=0, r=0, t=60, b=0)
    )
    
    return fig

# 创建地球
print("正在创建Mesh3D地球...")
fig = create_earth_with_mesh3d()
add_equatorial_clock(fig)
if fig:
    fig.show()
else:
    print("创建失败")