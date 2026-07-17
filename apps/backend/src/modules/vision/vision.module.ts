import { Module } from '@nestjs/common';
import { VisionController } from './controllers/vision.controller';
import { VisionService } from './services/vision.service';
import { VisionRepository } from './repositories/vision.repository';

@Module({
  controllers: [VisionController],
  providers: [VisionService, VisionRepository],
  exports: [VisionService, VisionRepository],
})
export class VisionModule {}
