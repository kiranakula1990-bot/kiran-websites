import { Pipe, PipeTransform } from '@angular/core';

export interface TextSegment {
  text: string;
  /** Internal path (e.g. "/solutions/cip-cleaning-chemicals/") when the segment is a link. */
  path?: string;
}

/** Matches [label](/internal/path/). Only site-relative paths are treated as links. */
const LINK = /\[([^\]]+)\]\((\/[^)\s]*)\)/g;

/**
 * Splits content text into plain and link segments so the template can render inline
 * links with routerLink, without innerHTML. Text without link markup returns one segment.
 */
@Pipe({ name: 'linkSegments', pure: true })
export class LinkSegmentsPipe implements PipeTransform {
  transform(value: string | null | undefined): TextSegment[] {
    if (!value) return [];
    const segments: TextSegment[] = [];
    let last = 0;
    for (const match of value.matchAll(LINK)) {
      const start = match.index ?? 0;
      if (start > last) segments.push({ text: value.slice(last, start) });
      segments.push({ text: match[1], path: match[2] });
      last = start + match[0].length;
    }
    if (last < value.length) segments.push({ text: value.slice(last) });
    return segments;
  }
}
