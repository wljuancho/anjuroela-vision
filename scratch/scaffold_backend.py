import os
import sys

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {path}")

# Root folder
workspace = r"C:\Users\User\Documents\angel vision"

# ----------------- BACKEND SCAFFOLDING -----------------
backend_root = os.path.join(workspace, "apps", "backend")

# package.json
package_json = """{
  "name": "angel-vision-backend",
  "version": "1.0.0",
  "description": "Angel Vision Backend - Modular Monolith",
  "main": "dist/src/main.js",
  "scripts": {
    "build": "nest build",
    "format": "prettier --write \\"src/**/*.ts\\"",
    "start": "nest start",
    "start:dev": "nest start --watch",
    "start:debug": "nest start --debug --watch",
    "start:prod": "node dist/src/main",
    "lint": "eslint \\"{src,apps,libs,test}/**/*.ts\\" --fix"
  },
  "dependencies": {
    "@nestjs/common": "^10.0.0",
    "@nestjs/core": "^10.0.0",
    "@nestjs/platform-express": "^10.0.0",
    "@nestjs/swagger": "^7.0.0",
    "@nestjs/jwt": "^10.0.0",
    "@nestjs/throttler": "^5.0.0",
    "@prisma/client": "^5.0.0",
    "argon2": "^0.31.0",
    "bullmq": "^4.0.0",
    "class-transformer": "^0.5.1",
    "class-validator": "^0.14.0",
    "dotenv": "^16.3.1",
    "helmet": "^7.0.0",
    "ioredis": "^5.3.2",
    "reflect-metadata": "^0.1.13",
    "rxjs": "^7.8.1"
  },
  "devDependencies": {
    "@nestjs/cli": "^10.0.0",
    "@nestjs/schematics": "^10.0.0",
    "@nestjs/testing": "^10.0.0",
    "@types/express": "^4.17.17",
    "@types/node": "^20.3.1",
    "prisma": "^5.0.0",
    "typescript": "^5.1.3"
  }
}
"""
create_file(os.path.join(backend_root, "package.json"), package_json)

# tsconfig.json
tsconfig_json = """{
  "compilerOptions": {
    "module": "commonjs",
    "declaration": true,
    "removeComments": true,
    "emitDecoratorMetadata": true,
    "experimentalDecorators": true,
    "allowSyntheticDefaultImports": true,
    "target": "ES2021",
    "sourceMap": true,
    "outDir": "./dist",
    "baseUrl": "./",
    "incremental": true,
    "skipLibCheck": true,
    "strictNullChecks": false,
    "noImplicitAny": false,
    "strictBindCallApply": false,
    "forceConsistentCasingInFileNames": false,
    "noFallthroughCasesInSwitch": false
  }
}
"""
create_file(os.path.join(backend_root, "tsconfig.json"), tsconfig_json)

# nest-cli.json
nest_cli = """{
  "$schema": "https://json.schemastore.org/nest-cli",
  "collection": "@nestjs/schematics",
  "sourceRoot": "src"
}
"""
create_file(os.path.join(backend_root, "nest-cli.json"), nest_cli)

# Prisma schema
prisma_schema = """datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id        String   @id @default(uuid())
  email     String   @unique
  password  String
  role      String   @default("OPERATOR")
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}
"""
create_file(os.path.join(backend_root, "prisma", "schema.prisma"), prisma_schema)

# Main and App Module
main_ts = """import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { ValidationPipe } from '@nestjs/common';
import helmet from 'helmet';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.setGlobalPrefix('api');
  app.use(helmet());
  app.enableCors();
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));

  const config = new DocumentBuilder()
    .setTitle('Angel Vision API')
    .setDescription('The Angel Vision Backend Monolith API description')
    .setVersion('1.0')
    .addBearerAuth()
    .build();
  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('api/docs', app, document);

  await app.listen(3000);
}
bootstrap();
"""
create_file(os.path.join(backend_root, "src", "main.ts"), main_ts)

modules = ["auth", "users", "products", "invoices", "returns", "reports", "vision", "audit", "notifications", "settings"]

app_module_imports = []
app_module_modules = []
for mod in modules:
    camel = mod.capitalize()
    app_module_imports.append(f"import {{ {camel}Module }} from './modules/{mod}/{mod}.module';")
    app_module_modules.append(f"    {camel}Module,")

app_module_ts = f"""import {{ Module }} from '@nestjs/common';
import {{ ThrottlerModule }} from '@nestjs/throttler';
{"\n".join(app_module_imports)}

@Module({{
  imports: [
    ThrottlerModule.forRoot([{{
      ttl: 60,
      limit: 100,
    }}]),
{"\n".join(app_module_modules)}
  ],
}})
export class AppModule {{}}
"""
create_file(os.path.join(backend_root, "src", "app.module.ts"), app_module_ts)

# Scaffold each backend module
for mod in modules:
    camel = mod.capitalize()
    mod_dir = os.path.join(backend_root, "src", "modules", mod)
    
    # Files
    create_file(os.path.join(mod_dir, f"{mod}.module.ts"), f"""import {{ Module }} from '@nestjs/common';
import {{ {camel}Controller }} from './controllers/{mod}.controller';
import {{ {camel}Service }} from './services/{mod}.service';
import {{ {camel}Repository }} from './repositories/{mod}.repository';

@Module({{
  controllers: [{camel}Controller],
  providers: [{camel}Service, {camel}Repository],
  exports: [{camel}Service, {camel}Repository],
}})
export class {camel}Module {{}}
""")
    create_file(os.path.join(mod_dir, "controllers", f"{mod}.controller.ts"), f"""import {{ Controller }} from '@nestjs/common';
import {{ ApiTags }} from '@nestjs/swagger';
import {{ {camel}Service }} from '../services/{mod}.service';

@ApiTags('{camel}')
@Controller('{mod}')
export class {camel}Controller {{
  constructor(private readonly {mod}Service: {camel}Service) {{}}
}}
""")
    create_file(os.path.join(mod_dir, "services", f"{mod}.service.ts"), f"""import {{ Injectable }} from '@nestjs/common';
import {{ {camel}Repository }} from '../repositories/{mod}.repository';

@Injectable()
export class {camel}Service {{
  constructor(private readonly {mod}Repository: {camel}Repository) {{}}
}}
""")
    create_file(os.path.join(mod_dir, "repositories", f"{mod}.repository.ts"), f"""import {{ Injectable }} from '@nestjs/common';

@Injectable()
export class {camel}Repository {{}}
""")
    create_file(os.path.join(mod_dir, "entities", f"{mod}.entity.ts"), f"""export class {camel}Entity {{}}
""")
    create_file(os.path.join(mod_dir, "dtos", f"create-{mod}.dto.ts"), f"""export class Create{camel}Dto {{}}
""")
    create_file(os.path.join(mod_dir, "mappers", f"{mod}.mapper.ts"), f"""export class {camel}Mapper {{}}
""")
    create_file(os.path.join(mod_dir, "use-cases", f"execute-{mod}.usecase.ts"), f"""export class Execute{camel}UseCase {{}}
""")
    create_file(os.path.join(mod_dir, "interfaces", f"{mod}.interface.ts"), f"""export interface I{camel} {{}}
""")
    create_file(os.path.join(mod_dir, "validation", f"{mod}.validator.ts"), f"""export class {camel}Validator {{}}
""")

print("Backend scaffolding completed successfully.")
