FROM node:18-alpine AS development

WORKDIR /usr/src/app

COPY apps/backend/package*.json ./

RUN npm install

COPY apps/backend/ .

RUN npx prisma generate

EXPOSE 3000

CMD ["npm", "run", "start:dev"]
