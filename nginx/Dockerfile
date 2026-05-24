FROM nginx:latest

# Eliminamos la configuración por defecto que trae Nginx
RUN rm /etc/nginx/conf.d/default.conf

# Copiamos nuestro archivo de configuración personalizado
COPY nginx.conf /etc/nginx/conf.d/