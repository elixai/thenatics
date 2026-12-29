import { describe, expect, it } from 'vitest';
import { route, travelSeconds } from './poses';

describe('athlete positions', () => {
  it('stays put when he is already there', () => {
    expect(route('pike', 'pike')).toEqual(['pike']);
    expect(travelSeconds('pike', 'pike')).toBe(0);
  });
  it('goes through the plank to reach the forearms and the pike', () => {
    expect(route('stand', 'forearm-plank')).toEqual(['stand', 'plank', 'forearm-plank']);
    expect(route('pike', 'forearm-plank')).toEqual(['pike', 'plank', 'forearm-plank']);
  });
  it('stands up before taking the low bars', () => {
    expect(route('forearm-plank', 'tuck-hold')).toEqual(['forearm-plank', 'plank', 'stand', 'tuck-hold']);
  });
  it('gets up off his back before he jumps to the bar', () => {
    expect(route('lying', 'hang')).toEqual(['lying', 'stand', 'hang']);
    expect(travelSeconds('lying', 'hang')).toBeCloseTo(4.3);
  });
  it('steps down from the dip bars before he gets on the floor', () => {
    expect(route('support', 'plank')).toEqual(['support', 'stand', 'plank']);
  });
  it('moves only his hands between the pikes on the box', () => {
    expect(route('diamond-pike', 'wide-pike')).toEqual(['diamond-pike', 'box-pike', 'wide-pike']);
  });
  it('stays on the floor between the seated positions', () => {
    expect(route('seated-hold', 'lean-hold')).toEqual(['seated-hold', 'seated', 'lean-hold']);
  });
  it('takes as long as its movements', () => {
    expect(travelSeconds('stand', 'forearm-plank')).toBeCloseTo(3.05);
    expect(travelSeconds('forearm-plank', 'stand')).toBeCloseTo(3.05);
    expect(travelSeconds('stand', 'tuck-hold')).toBeCloseTo(2.6);
  });
});
