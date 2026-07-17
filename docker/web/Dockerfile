FROM node:18-alpine AS development

WORKDIR /usr/src/app

COPY apps/web/package*.json ./

RUN npm install

COPY apps/web/ .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host"]
