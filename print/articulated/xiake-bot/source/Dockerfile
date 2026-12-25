FROM python:3.13-slim
RUN pip install --no-cache-dir numpy scipy trimesh manifold3d pillow networkx && find / -name tests -type d -path '*site-packages*' -prune -exec rm -rf {} + 
