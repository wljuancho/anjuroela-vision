import { Injectable } from '@nestjs/common';
import { ReturnsRepository } from '../repositories/returns.repository';

@Injectable()
export class ReturnsService {
  constructor(private readonly returnsRepository: ReturnsRepository) {}
}
