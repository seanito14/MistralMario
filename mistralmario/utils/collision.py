import pygame


def check_collision(entity1, entity2):
    return entity1.rect.colliderect(entity2.rect)


def check_tile_collision(entity, tiles, tile_size=16):
    for y in range(len(tiles)):
        for x in range(len(tiles[y])):
            tile = tiles[y][x]
            if tile != 0:
                tile_rect = pygame.Rect(
                    x * tile_size, y * tile_size, tile_size, tile_size
                )
                if entity.rect.colliderect(tile_rect):
                    return True
    return False
