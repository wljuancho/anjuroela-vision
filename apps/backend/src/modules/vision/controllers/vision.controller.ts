import { Controller } from '@nestjs/common';
import { ApiTags } from '@nestjs/swagger';
import { VisionService } from '../services/vision.service';

@ApiTags('Vision')
@Controller('vision')
export class VisionController {
  constructor(private readonly visionService: VisionService) {}
}
