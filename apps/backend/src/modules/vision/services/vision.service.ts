import { Injectable } from '@nestjs/common';
import { VisionRepository } from '../repositories/vision.repository';

@Injectable()
export class VisionService {
  constructor(private readonly visionRepository: VisionRepository) {}
}
